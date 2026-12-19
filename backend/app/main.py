"""FastAPI backend entrypoint for AI TOON STUDIO."""
import random
import shutil
import uuid
from pathlib import Path
from typing import List, Optional

from fastapi import BackgroundTasks, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import (
    ASPECT_RATIOS,
    AUDIO_DIR,
    CARTOON_STYLES,
    CORS_ORIGINS,
    DURATIONS,
    LANGUAGES,
    MUSIC_DIR,
    MUSIC_MOODS,
    SCENES_DIR,
    STORAGE_DIR,
    STORY_TEMPLATES,
    VIDEOS_DIR,
)
from .database import create_project, delete_project, get_project, init_db, list_projects
from .models import ProjectResponse, StoryGenerateRequest, StoryGenerateResponse, VideoCreateRequest
from .services.pipeline import run_video_pipeline
from .services.story_generator import generate_story

app = FastAPI(
    title="AI TOON STUDIO API",
    description="Free, open-source AI cartoon story & video creation backend.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS + ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve generated media files
app.mount("/media", StaticFiles(directory=str(STORAGE_DIR)), name="media")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/api/health")
def health_check():
    ffmpeg_ok = shutil.which("ffmpeg") is not None
    return {
        "status": "ok",
        "app": "AI TOON STUDIO",
        "ffmpeg_available": ffmpeg_ok,
    }


@app.get("/api/meta")
def get_metadata():
    return {
        "styles": list(CARTOON_STYLES.values()),
        "languages": list(LANGUAGES.values()),
        "aspect_ratios": [
            {"id": k, **v} for k, v in ASPECT_RATIOS.items()
        ],
        "durations": DURATIONS,
        "music_moods": list(MUSIC_MOODS.values()),
        "templates": STORY_TEMPLATES,
    }


@app.post("/api/stories/generate", response_model=StoryGenerateResponse)
def api_generate_story(req: StoryGenerateRequest):
    story = generate_story(
        prompt=req.prompt,
        style=req.style,
        duration=req.duration,
        language=req.language,
        category=req.category,
    )
    return story


@app.post("/api/videos", response_model=ProjectResponse)
def api_create_video(req: VideoCreateRequest, background_tasks: BackgroundTasks):
    project_id = uuid.uuid4().hex[:12]
    style = req.style if req.style in CARTOON_STYLES else "3d_cartoon"
    language = req.language if req.language in LANGUAGES else "en"
    aspect_ratio = req.aspect_ratio if req.aspect_ratio in ASPECT_RATIOS else "16:9"
    music_mood = req.music_mood if req.music_mood in MUSIC_MOODS else "playful"
    seed = random.randint(100, 99999)

    initial_title = (req.story_title or req.title or req.prompt.strip())[:52]

    record = {
        "id": project_id,
        "title": initial_title,
        "prompt": req.prompt.strip(),
        "summary": req.summary or "",
        "moral": req.moral or "",
        "style": style,
        "language": language,
        "duration": req.duration,
        "aspect_ratio": aspect_ratio,
        "music_mood": music_mood,
        "include_subtitles": 1 if req.include_subtitles else 0,
        "include_music": 1 if req.include_music else 0,
        "status": "queued",
        "progress": 2,
        "stage_message": "Queued for animation...",
        "error_message": None,
        "video_filename": None,
        "thumbnail_filename": None,
        "story_provider": "builtin",
        "image_provider": "pending",
        "tts_provider": "pending",
        "seed": seed,
        "characters_json": "[]",
        "scenes_json": "[]",
    }
    project = create_project(record)

    prefilled = {
        "include_subtitles": req.include_subtitles,
        "include_music": req.include_music,
        "story_title": req.story_title,
        "summary": req.summary,
        "moral": req.moral,
        "characters": [c.model_dump() for c in req.characters] if req.characters else None,
        "scenes": [s.model_dump() for s in req.scenes] if req.scenes else None,
    }
    background_tasks.add_task(run_video_pipeline, project_id, prefilled)
    return project


@app.get("/api/videos", response_model=List[ProjectResponse])
def api_list_videos(
    status: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
):
    return list_projects(status=status, search=search)


@app.get("/api/videos/{project_id}", response_model=ProjectResponse)
def api_get_video(project_id: str):
    project = get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Video project not found")
    return project


@app.get("/api/videos/{project_id}/download")
def api_download_video(project_id: str):
    project = get_project(project_id)
    if not project or not project.get("video_url"):
        raise HTTPException(status_code=404, detail="Video file not ready")
    mp4_path = VIDEOS_DIR / f"{project_id}.mp4"
    if not mp4_path.exists():
        raise HTTPException(status_code=404, detail="Video file missing on disk")
    safe_name = (
        "".join(c if c.isalnum() or c in " -_" else "" for c in project["title"])
        .strip()
        .replace(" ", "_")
        or project_id
    )
    return FileResponse(str(mp4_path), media_type="video/mp4", filename=f"{safe_name}.mp4")


@app.delete("/api/videos/{project_id}")
def api_delete_video(project_id: str):
    project = get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Video project not found")

    mp4_path = VIDEOS_DIR / f"{project_id}.mp4"
    if mp4_path.exists():
        mp4_path.unlink(missing_ok=True)
    music_path = MUSIC_DIR / f"{project_id}_music.wav"
    if music_path.exists():
        music_path.unlink(missing_ok=True)
    for p in SCENES_DIR.glob(f"{project_id}_*"):
        p.unlink(missing_ok=True)
    for p in AUDIO_DIR.glob(f"{project_id}_*"):
        p.unlink(missing_ok=True)

    delete_project(project_id)
    return {"deleted": True, "id": project_id}


# --- Single-Container Production Frontend Hosting ---
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
if STATIC_DIR.exists():
    assets_dir = STATIC_DIR / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        candidate = (STATIC_DIR / full_path).resolve()
        if full_path and candidate.is_file() and STATIC_DIR.resolve() in candidate.parents:
            return FileResponse(str(candidate))
        index_file = STATIC_DIR / "index.html"
        if index_file.exists():
            return FileResponse(str(index_file))
        raise HTTPException(status_code=404, detail="Frontend build not found")
