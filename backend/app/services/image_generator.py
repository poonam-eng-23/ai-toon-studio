"""Free cartoon scene image generator: Pollinations.ai + optional HF Inference + rich Pillow fallback."""
import math
import random
from pathlib import Path
from typing import List, Optional, Tuple
from urllib.parse import quote

import requests
from PIL import Image, ImageDraw, ImageFont

from ..config import CARTOON_STYLES, HF_API_TOKEN, HF_IMAGE_MODEL, IMAGE_PROVIDER


def _load_font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def _try_pollinations(
    prompt: str,
    width: int,
    height: int,
    seed: int,
    output_path: Path,
) -> bool:
    """Use Pollinations.ai free image generation endpoint (no API key required)."""
    encoded = quote(prompt[:850], safe="")
    url = f"https://image.pollinations.ai/prompt/{encoded}?width={width}&height={height}&seed={seed}&nologo=true&enhance=true"
    try:
        resp = requests.get(url, timeout=45)
        if resp.ok and resp.headers.get("content-type", "").startswith("image/") and len(resp.content) > 5000:
            output_path.write_bytes(resp.content)
            # Verify readable image
            with Image.open(output_path) as img:
                img.convert("RGB").resize((width, height), Image.Resampling.LANCZOS).save(output_path, "PNG")
            return True
    except Exception:
        pass
    return False


def _try_huggingface(
    prompt: str,
    width: int,
    height: int,
    output_path: Path,
) -> bool:
    if not HF_API_TOKEN:
        return False
    url = f"https://api-inference.huggingface.co/models/{HF_IMAGE_MODEL}"
    headers = {"Authorization": f"Bearer {HF_API_TOKEN}"}
    try:
        resp = requests.post(url, headers=headers, json={"inputs": prompt[:700]}, timeout=45)
        if resp.ok and resp.headers.get("content-type", "").startswith("image/") and len(resp.content) > 5000:
            output_path.write_bytes(resp.content)
            with Image.open(output_path) as img:
                img.convert("RGB").resize((width, height), Image.Resampling.LANCZOS).save(output_path, "PNG")
            return True
    except Exception:
        pass
    return False


def _lerp_color(c1: Tuple[int, int, int], c2: Tuple[int, int, int], t: float) -> Tuple[int, int, int]:
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def render_procedural_cartoon(
    scene_title: str,
    scene_number: int,
    total_scenes: int,
    style: str,
    width: int,
    height: int,
    seed: int,
    output_path: Path,
    character_name: str = "Hero",
) -> None:
    """High-craft offline cartoon storybook illustration rendered with Pillow."""
    rng = random.Random(seed + scene_number * 31)
    style_meta = CARTOON_STYLES.get(style, CARTOON_STYLES["3d_cartoon"])
    p = style_meta["palette"]

    img = Image.new("RGB", (width, height), p[0])
    draw = ImageDraw.Draw(img, "RGBA")

    # Sky vertical gradient shifting gently across scenes for story arc progression
    top_col = _lerp_color(p[0], p[1], (scene_number - 1) / max(1, total_scenes - 1) * 0.45)
    mid_col = _lerp_color(p[1], p[3], 0.55)
    for y in range(height):
        t = y / max(1, height - 1)
        col = _lerp_color(top_col, mid_col, min(1.0, t * 1.15))
        draw.line([(0, y), (width, y)], fill=col)

    # Radiant sun / magical moon
    sun_x = int(width * (0.22 + (scene_number % 3) * 0.28))
    sun_y = int(height * 0.24)
    sun_r = int(min(width, height) * 0.11)
    for glow in range(4, 0, -1):
        alpha = 32 if glow > 1 else 230
        r = sun_r + glow * int(sun_r * 0.35)
        draw.ellipse([sun_x - r, sun_y - r, sun_x + r, sun_y + r], fill=(255, 240, 170, alpha))

    # Fluffy cartoon clouds
    for i in range(4):
        cx = int(rng.uniform(0.08, 0.92) * width)
        cy = int(rng.uniform(0.12, 0.36) * height)
        cw = int(min(width, height) * rng.uniform(0.08, 0.13))
        for dx, dy, sr in [(-cw, 8, 0.7), (0, -8, 1.0), (cw, 6, 0.75)]:
            rr = int(cw * sr)
            draw.ellipse([cx + dx - rr, cy + dy - rr * 0.65, cx + dx + rr, cy + dy + rr * 0.65], fill=(255, 255, 255, 210))

    # Rolling hills (layered depth)
    horizon_y = int(height * 0.64)
    hill_colors = [
        _lerp_color(p[2], (45, 110, 85), 0.35),
        _lerp_color(p[2], (34, 150, 95), 0.55) if style != "indian_village" else (74, 180, 92),
        _lerp_color(p[3], (110, 210, 120), 0.35) if style != "indian_village" else (245, 185, 92),
    ]
    for layer, hc in enumerate(hill_colors):
        pts = [(0, height)]
        amp = height * (0.06 + layer * 0.015)
        base = horizon_y + layer * int(height * 0.08)
        phase = seed * 0.2 + layer * 1.9 + scene_number * 0.6
        for x in range(0, width + 24, 24):
            y = base + math.sin(x / (width * 0.26) + phase) * amp
            pts.append((x, y))
        pts.append((width, height))
        draw.polygon(pts, fill=hc + (255,))

    # Stylized tree / banyan tree / hut accents
    tree_x = int(width * 0.14) if scene_number % 2 == 1 else int(width * 0.84)
    trunk_w = int(min(width, height) * 0.04)
    trunk_h = int(height * 0.22)
    base_y = int(height * 0.78)
    draw.rounded_rectangle(
        [tree_x - trunk_w // 2, base_y - trunk_h, tree_x + trunk_w // 2, base_y],
        radius=8,
        fill=(120, 72, 42, 255),
    )
    canopy_r = int(min(width, height) * 0.12)
    for ox, oy, cr in [(-canopy_r * 0.6, 0, 0.75), (0, -canopy_r * 0.45, 1.0), (canopy_r * 0.6, 0, 0.75)]:
        rr = int(canopy_r * cr)
        col = (34, 197, 94, 245) if style != "fairytale" else (192, 132, 252, 240)
        draw.ellipse([tree_x + ox - rr, base_y - trunk_h + oy - rr, tree_x + ox + rr, base_y - trunk_h + oy + rr], fill=col)

    # Cute smiling cartoon hero silhouette/mascot centered
    hx = int(width * (0.48 + ((scene_number % 3) - 1) * 0.06))
    hy = int(height * 0.63)
    hr = int(min(width, height) * 0.115)

    # Ground shadow
    draw.ellipse([hx - hr * 0.9, hy + hr * 1.12, hx + hr * 0.9, hy + hr * 1.38], fill=(20, 20, 40, 65))
    # Body
    body_col = _lerp_color(p[0], (139, 92, 246), 0.5)
    draw.rounded_rectangle([hx - hr * 0.72, hy + hr * 0.15, hx + hr * 0.72, hy + hr * 1.25], radius=int(hr * 0.45), fill=body_col + (255,))
    # Scarf/accent badge
    draw.rounded_rectangle([hx - hr * 0.55, hy + hr * 0.25, hx + hr * 0.55, hy + hr * 0.46], radius=10, fill=(250, 204, 21, 255))
    # Head
    draw.ellipse([hx - hr * 0.78, hy - hr * 0.95, hx + hr * 0.78, hy + hr * 0.55], fill=(255, 224, 189, 255), outline=(60, 40, 60, 120), width=3)
    # Ears
    draw.ellipse([hx - hr * 0.96, hy - hr * 0.35, hx - hr * 0.65, hy + hr * 0.02], fill=(255, 210, 170, 255))
    draw.ellipse([hx + hr * 0.65, hy - hr * 0.35, hx + hr * 0.96, hy + hr * 0.02], fill=(255, 210, 170, 255))
    # Hair tuft
    draw.pieslice([hx - hr * 0.8, hy - hr * 1.0, hx + hr * 0.8, hy - hr * 0.1], 180, 360, fill=(65, 42, 85, 255))
    # Expressive eyes
    eye_dx = int(hr * 0.28)
    eye_y = int(hy - hr * 0.22)
    er = max(6, int(hr * 0.13))
    for ex in (hx - eye_dx, hx + eye_dx):
        draw.ellipse([ex - er, eye_y - er, ex + er, eye_y + er], fill=(35, 28, 56, 255))
        draw.ellipse([ex - er // 2, eye_y - er // 2, ex, eye_y], fill=(255, 255, 255, 255))
    # Rosy cheeks
    cr = max(5, int(hr * 0.11))
    draw.ellipse([hx - hr * 0.52 - cr, hy - cr, hx - hr * 0.52 + cr, hy + cr], fill=(244, 114, 182, 130))
    draw.ellipse([hx + hr * 0.52 - cr, hy - cr, hx + hr * 0.52 + cr, hy + cr], fill=(244, 114, 182, 130))
    # Happy smile
    draw.arc([hx - hr * 0.26, hy - hr * 0.15, hx + hr * 0.26, hy + hr * 0.22], 15, 165, fill=(75, 35, 55, 255), width=4)

    # Sparkles
    for _ in range(18):
        sx = int(rng.uniform(0.05, 0.95) * width)
        sy = int(rng.uniform(0.05, 0.55) * height)
        sr = rng.randint(3, 8)
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 255, 220, rng.randint(120, 230)))

    # Scene badge top-left
    badge_font = _load_font(max(18, int(height * 0.03)), bold=True)
    badge_text = f"SCENE {scene_number}/{total_scenes} · {style_meta['name'].upper()}"
    bbox = draw.textbbox((0, 0), badge_text, font=badge_font)
    bw = bbox[2] - bbox[0] + 34
    bh = bbox[3] - bbox[1] + 20
    draw.rounded_rectangle([24, 24, 24 + bw, 24 + bh], radius=bh // 2, fill=(24, 18, 52, 175))
    draw.text((41, 32), badge_text, font=badge_font, fill=(255, 255, 255, 255))

    # Title ribbon top-right (compact)
    title_font = _load_font(max(16, int(height * 0.026)), bold=True)
    t_text = scene_title[:36]
    tb = draw.textbbox((0, 0), t_text, font=title_font)
    tw = tb[2] - tb[0] + 28
    if 24 + bw + tw + 40 < width:
        draw.rounded_rectangle([width - tw - 24, 24, width - 24, 24 + bh], radius=bh // 2, fill=(139, 92, 246, 185))
        draw.text((width - tw - 10, 34), t_text, font=title_font, fill=(255, 255, 255, 255))

    img.save(output_path, "PNG")


def generate_scene_image(
    visual_prompt: str,
    scene_title: str,
    scene_number: int,
    total_scenes: int,
    style: str,
    width: int,
    height: int,
    seed: int,
    output_path: Path,
    character_bible: str = "",
) -> str:
    """Generate a cartoon scene image and return the provider used."""
    full_prompt = f"{visual_prompt}. {character_bible}".strip() if character_bible else visual_prompt
    provider = IMAGE_PROVIDER

    if provider in ("auto", "pollinations"):
        if _try_pollinations(full_prompt, width, height, seed, output_path):
            return "pollinations.ai"

    if provider in ("auto", "huggingface"):
        if _try_huggingface(full_prompt, width, height, output_path):
            return f"huggingface ({HF_IMAGE_MODEL})"

    render_procedural_cartoon(
        scene_title=scene_title,
        scene_number=scene_number,
        total_scenes=total_scenes,
        style=style,
        width=width,
        height=height,
        seed=seed,
        output_path=output_path,
    )
    return "local-illustrated"
