"""FFmpeg video assembly engine: Ken Burns motion, stylized subtitle overlays, crossfades, and audio mixing."""
import subprocess
import textwrap
from pathlib import Path
from typing import List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont


def _load_subtitle_font(size: int) -> ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/NirmalaB.ttf",  # Great Indic script support on Windows
        "C:/Windows/Fonts/arialbd.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def _create_subtitle_overlay(
    text: str,
    width: int,
    height: int,
    output_png: Path,
) -> Path:
    """Create a transparent PNG with a crisp rounded subtitle pill at the bottom."""
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    clean = (text or "").strip()
    if not clean:
        overlay.save(output_png, "PNG")
        return output_png

    draw = ImageDraw.Draw(overlay, "RGBA")
    font_size = max(20, int(min(width, height) * 0.038))
    font = _load_subtitle_font(font_size)

    wrap_chars = max(24, int(width / (font_size * 0.56)))
    lines = textwrap.wrap(clean, width=wrap_chars)[:3]
    joined = "\n".join(lines)

    bbox = draw.multiline_textbbox((0, 0), joined, font=font, spacing=8, align="center")
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    pad_x, pad_y = 28, 16
    box_w = min(width - 48, tw + pad_x * 2)
    box_h = th + pad_y * 2
    x0 = (width - box_w) // 2
    y0 = height - box_h - int(height * 0.065)

    draw.rounded_rectangle([x0, y0, x0 + box_w, y0 + box_h], radius=22, fill=(18, 14, 42, 205), outline=(196, 181, 253, 180), width=2)
    tx = (width - tw) // 2
    ty = y0 + pad_y - bbox[1]
    draw.multiline_text((tx, ty), joined, font=font, fill=(255, 255, 255, 255), spacing=8, align="center")

    overlay.save(output_png, "PNG")
    return output_png


def _build_motion_filter(motion: str, frames: int, width: int, height: int, fps: int = 24) -> str:
    """Return FFmpeg zoompan filter string for smooth Ken Burns animation."""
    if motion == "zoom_out":
        z_expr = f"if(eq(on,1),1.14,max(1.0,zoom-0.0012))"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih/2-(ih/zoom/2)"
    elif motion == "pan_right":
        z_expr = "1.12"
        x_expr = f"(iw-iw/zoom)*(on/{max(1, frames)})"
        y_expr = "ih/2-(ih/zoom/2)"
    elif motion == "pan_left":
        z_expr = "1.12"
        x_expr = f"(iw-iw/zoom)*(1-on/{max(1, frames)})"
        y_expr = "ih/2-(ih/zoom/2)"
    else:  # zoom_in
        z_expr = "min(zoom+0.0012,1.14)"
        x_expr = "iw/2-(iw/zoom/2)"
        y_expr = "ih/2-(ih/zoom/2)"

    return f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':d={frames}:s={width}x{height}:fps={fps},format=yuv420p"


def _run_ffmpeg(args: List[str]) -> None:
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + args
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg failed: {proc.stderr.strip() or proc.stdout.strip()}")


def assemble_cartoon_video(
    scene_assets: List[dict],
    width: int,
    height: int,
    include_subtitles: bool,
    music_wav: Optional[Path],
    temp_dir: Path,
    output_mp4: Path,
) -> Tuple[Path, float]:
    """Assemble scene images + narration + subtitles + background music into final H.264/AAC MP4."""
    fps = 24
    clip_paths: List[Path] = []
    total_duration = 0.0

    for idx, asset in enumerate(scene_assets):
        img_path = Path(asset["image_path"])
        audio_path = Path(asset["audio_path"])
        dur = max(2.5, float(asset["duration"]))
        frames = int(dur * fps)
        motion = asset.get("camera_motion", "zoom_in")
        subtitle_text = asset.get("subtitle_text", "")

        clip_path = temp_dir / f"scene_clip_{idx + 1}.mp4"
        motion_filter = _build_motion_filter(motion, frames, width, height, fps)

        if include_subtitles and subtitle_text:
            sub_png = temp_dir / f"sub_{idx + 1}.png"
            _create_subtitle_overlay(subtitle_text, width, height, sub_png)
            filter_complex = f"[0:v]{motion_filter}[bg];[bg][1:v]overlay=0:0:shortest=1[vout]"
            _run_ffmpeg(
                [
                    "-loop", "1", "-t", f"{dur:.2f}", "-i", str(img_path),
                    "-loop", "1", "-t", f"{dur:.2f}", "-i", str(sub_png),
                    "-i", str(audio_path),
                    "-filter_complex", filter_complex,
                    "-map", "[vout]", "-map", "2:a",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                    "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
                    "-t", f"{dur:.2f}", "-shortest",
                    "-pix_fmt", "yuv420p",
                    str(clip_path),
                ]
            )
        else:
            _run_ffmpeg(
                [
                    "-loop", "1", "-t", f"{dur:.2f}", "-i", str(img_path),
                    "-i", str(audio_path),
                    "-vf", motion_filter,
                    "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                    "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
                    "-t", f"{dur:.2f}", "-shortest",
                    "-pix_fmt", "yuv420p",
                    str(clip_path),
                ]
            )

        clip_paths.append(clip_path)
        total_duration += dur

    # Concatenate all scene clips cleanly
    concat_txt = temp_dir / "concat.txt"
    concat_txt.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in clip_paths),
        encoding="utf-8",
    )
    stitched_mp4 = temp_dir / "stitched.mp4"
    _run_ffmpeg(
        [
            "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-c:a", "aac", "-b:a", "128k",
            "-pix_fmt", "yuv420p",
            str(stitched_mp4),
        ]
    )

    # Mix background music (ducked softly under narration) if enabled
    if music_wav and music_wav.exists():
        _run_ffmpeg(
            [
                "-i", str(stitched_mp4),
                "-i", str(music_wav),
                "-filter_complex", "[0:a]volume=1.0[narr];[1:a]volume=0.28[bgm];[narr][bgm]amix=inputs=2:duration=first:dropout_transition=2[aout]",
                "-map", "0:v", "-map", "[aout]",
                "-c:v", "copy",
                "-c:a", "aac", "-b:a", "160k",
                "-movflags", "+faststart",
                str(output_mp4),
            ]
        )
    else:
        _run_ffmpeg(
            [
                "-i", str(stitched_mp4),
                "-c:v", "copy", "-c:a", "copy",
                "-movflags", "+faststart",
                str(output_mp4),
            ]
        )

    return output_mp4, round(total_duration, 1)
