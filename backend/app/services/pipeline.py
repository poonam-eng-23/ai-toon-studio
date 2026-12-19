"""Background generation pipeline orchestrating story, scenes, narration, music, and FFmpeg assembly."""
import json
import shutil
import traceback
from pathlib import Path
from typing import Any, Dict, List

from ..config import ASPECT_RATIOS, AUDIO_DIR, MUSIC_DIR, SCENES_DIR, TEMP_DIR, VIDEOS_DIR
from ..database import get_project, update_project
from .image_generator import generate_scene_image
from .music_generator import generate_background_music
from .story_generator import generate_story
from .tts_generator import generate_narration_audio
from .video_assembler import assemble_cartoon_video


def run_video_pipeline(project_id: str, prefilled: Dict[str, Any]) -> None:
    """Execute the end-to-end free cartoon video generation pipeline."""
    proj_temp = TEMP_DIR / project_id
    proj_temp.mkdir(parents=True, exist_ok=True)
    try:
        project = get_project(project_id)
        if not project:
            return

        seed = project["seed"]
        style = project["style"]
        language = project["language"]
        duration = project["duration"]
        aspect_ratio = project["aspect_ratio"]
        music_mood = project["music_mood"]
        include_subtitles = bool(prefilled.get("include_subtitles", True))
        include_music = bool(prefilled.get("include_music", True))

        dims = ASPECT_RATIOS.get(aspect_ratio, ASPECT_RATIOS["16:9"])
        width, height = dims["width"], dims["height"]

        # Step 1: Story & Characters
        update_project(project_id, status="generating", progress=10, stage_message="Writing story script & locking character consistency...")

        if prefilled.get("scenes"):
            story = {
                "title": prefilled.get("story_title") or project["title"],
                "summary": prefilled.get("summary") or "",
                "moral": prefilled.get("moral") or "",
                "music_mood": music_mood,
                "story_provider": "user-edited",
                "characters": prefilled.get("characters") or [],
                "scenes": prefilled["scenes"],
            }
        else:
            story = generate_story(
                prompt=project["prompt"],
                style=style,
                duration=duration,
                language=language,
            )

        characters: List[Dict[str, Any]] = story.get("characters", [])
        scenes: List[Dict[str, Any]] = story.get("scenes", [])
        char_bible = " ".join(
            f"{c.get('name', '')}: {c.get('visual_description', '')}." for c in characters
        ).strip()

        update_project(
            project_id,
            title=story.get("title") or project["title"],
            summary=story.get("summary") or "",
            moral=story.get("moral") or "",
            story_provider=story.get("story_provider", "builtin"),
            characters_json=json.dumps(characters, ensure_ascii=False),
            scenes_json=json.dumps(scenes, ensure_ascii=False),
            progress=22,
            stage_message=f"Created {len(scenes)} scenes! Generating cartoon illustrations...",
        )

        # Step 2: Generate scene images + narration audio
        scene_assets: List[Dict[str, Any]] = []
        image_providers_used = set()
        tts_providers_used = set()
        thumb_filename = None
        total_scenes = max(1, len(scenes))

        for i, sc in enumerate(scenes):
            sc_num = i + 1
            pct = 25 + int((sc_num / total_scenes) * 48)
            update_project(
                project_id,
                progress=pct,
                stage_message=f"Animating Scene {sc_num} of {total_scenes}: {sc.get('title', '')}...",
            )

            img_filename = f"{project_id}_scene_{sc_num}.png"
            img_path = SCENES_DIR / img_filename
            img_prov = generate_scene_image(
                visual_prompt=sc.get("visual_prompt", project["prompt"]),
                scene_title=sc.get("title", f"Scene {sc_num}"),
                scene_number=sc_num,
                total_scenes=total_scenes,
                style=style,
                width=width,
                height=height,
                seed=seed,
                output_path=img_path,
                character_bible=char_bible,
            )
            image_providers_used.add(img_prov)
            if sc_num == 1:
                thumb_filename = img_filename

            # Narration + dialogue combined smoothly
            spoken_text = sc.get("narration", "")
            dialogue = (sc.get("dialogue") or "").strip()
            full_spoken = f"{spoken_text} {dialogue}".strip() if dialogue and len(spoken_text) < 120 else spoken_text
            target_dur = float(sc.get("duration_seconds") or (duration / total_scenes))

            audio_base = AUDIO_DIR / f"{project_id}_scene_{sc_num}"
            audio_path, actual_dur, tts_prov = generate_narration_audio(
                text=full_spoken,
                language=language,
                target_duration=target_dur,
                output_base=audio_base,
            )
            tts_providers_used.add(tts_prov)

            sc["image_url"] = f"/media/scenes/{img_filename}"
            sc["audio_url"] = f"/media/audio/{audio_path.name}"
            sc["duration_seconds"] = round(actual_dur, 1)

            scene_assets.append(
                {
                    "image_path": str(img_path),
                    "audio_path": str(audio_path),
                    "duration": actual_dur,
                    "camera_motion": sc.get("camera_motion", "zoom_in"),
                    "subtitle_text": spoken_text,
                }
            )

        # Step 3: Procedural background music
        total_est_dur = sum(a["duration"] for a in scene_assets)
        music_wav = None
        if include_music:
            update_project(project_id, progress=78, stage_message="Composing royalty-free background music...")
            music_wav = MUSIC_DIR / f"{project_id}_music.wav"
            generate_background_music(music_mood, total_est_dur, music_wav)

        # Step 4: FFmpeg Assembly
        update_project(project_id, progress=86, stage_message="Assembling cartoon video with FFmpeg, motion & subtitles...")
        video_filename = f"{project_id}.mp4"
        output_mp4 = VIDEOS_DIR / video_filename
        _, final_duration = assemble_cartoon_video(
            scene_assets=scene_assets,
            width=width,
            height=height,
            include_subtitles=include_subtitles,
            music_wav=music_wav,
            temp_dir=proj_temp,
            output_mp4=output_mp4,
        )

        # Step 5: Completed!
        update_project(
            project_id,
            status="completed",
            progress=100,
            stage_message="Your animated cartoon video is ready!",
            video_filename=video_filename,
            thumbnail_filename=thumb_filename,
            duration=int(round(final_duration)),
            image_provider=", ".join(sorted(image_providers_used)) or "local-illustrated",
            tts_provider=", ".join(sorted(tts_providers_used)) or "offline-chime",
            scenes_json=json.dumps(scenes, ensure_ascii=False),
        )
    except Exception as exc:
        traceback.print_exc()
        update_project(
            project_id,
            status="failed",
            stage_message="Video generation failed.",
            error_message=str(exc),
        )
    finally:
        shutil.rmtree(proj_temp, ignore_errors=True)
