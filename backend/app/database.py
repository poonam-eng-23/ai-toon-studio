"""SQLite database layer for AI TOON STUDIO."""
import json
import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from .config import DB_PATH, CARTOON_STYLES, LANGUAGES


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS projects (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                prompt TEXT NOT NULL,
                summary TEXT DEFAULT '',
                moral TEXT DEFAULT '',
                style TEXT NOT NULL,
                language TEXT NOT NULL,
                duration INTEGER NOT NULL,
                aspect_ratio TEXT NOT NULL,
                music_mood TEXT NOT NULL,
                include_subtitles INTEGER DEFAULT 1,
                include_music INTEGER DEFAULT 1,
                status TEXT NOT NULL,
                progress INTEGER DEFAULT 0,
                stage_message TEXT DEFAULT 'Queued',
                error_message TEXT,
                video_filename TEXT,
                thumbnail_filename TEXT,
                story_provider TEXT DEFAULT 'builtin',
                image_provider TEXT DEFAULT 'local',
                tts_provider TEXT DEFAULT 'offline',
                seed INTEGER DEFAULT 42,
                characters_json TEXT DEFAULT '[]',
                scenes_json TEXT DEFAULT '[]',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def create_project(record: Dict[str, Any]) -> Dict[str, Any]:
    now = _now_iso()
    record.setdefault("created_at", now)
    record.setdefault("updated_at", now)
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO projects (
                id, title, prompt, summary, moral, style, language, duration,
                aspect_ratio, music_mood, include_subtitles, include_music,
                status, progress, stage_message, error_message, video_filename,
                thumbnail_filename, story_provider, image_provider, tts_provider,
                seed, characters_json, scenes_json, created_at, updated_at
            ) VALUES (
                :id, :title, :prompt, :summary, :moral, :style, :language, :duration,
                :aspect_ratio, :music_mood, :include_subtitles, :include_music,
                :status, :progress, :stage_message, :error_message, :video_filename,
                :thumbnail_filename, :story_provider, :image_provider, :tts_provider,
                :seed, :characters_json, :scenes_json, :created_at, :updated_at
            )
            """,
            record,
        )
        conn.commit()
    return get_project(record["id"])


def update_project(project_id: str, **fields: Any) -> Optional[Dict[str, Any]]:
    if not fields:
        return get_project(project_id)
    fields["updated_at"] = _now_iso()
    set_clause = ", ".join(f"{k} = :{k}" for k in fields)
    fields["id"] = project_id
    with get_conn() as conn:
        conn.execute(f"UPDATE projects SET {set_clause} WHERE id = :id", fields)
        conn.commit()
    return get_project(project_id)


def _row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    d = dict(row)
    style_meta = CARTOON_STYLES.get(d["style"], {})
    lang_meta = LANGUAGES.get(d["language"], {})
    video_url = f"/media/videos/{d['video_filename']}" if d.get("video_filename") else None
    thumb_url = f"/media/scenes/{d['thumbnail_filename']}" if d.get("thumbnail_filename") else None
    try:
        characters = json.loads(d.get("characters_json") or "[]")
    except json.JSONDecodeError:
        characters = []
    try:
        scenes = json.loads(d.get("scenes_json") or "[]")
    except json.JSONDecodeError:
        scenes = []

    return {
        "id": d["id"],
        "title": d["title"],
        "prompt": d["prompt"],
        "summary": d.get("summary") or "",
        "moral": d.get("moral") or "",
        "style": d["style"],
        "style_name": style_meta.get("name", d["style"]),
        "language": d["language"],
        "language_name": lang_meta.get("name", d["language"]),
        "duration": d["duration"],
        "aspect_ratio": d["aspect_ratio"],
        "music_mood": d["music_mood"],
        "status": d["status"],
        "progress": d["progress"],
        "stage_message": d.get("stage_message") or "",
        "error_message": d.get("error_message"),
        "video_url": video_url,
        "thumbnail_url": thumb_url,
        "story_provider": d.get("story_provider") or "builtin",
        "image_provider": d.get("image_provider") or "local",
        "tts_provider": d.get("tts_provider") or "offline",
        "seed": d.get("seed") or 42,
        "characters": characters,
        "scenes": scenes,
        "created_at": d["created_at"],
        "updated_at": d["updated_at"],
    }


def get_project(project_id: str) -> Optional[Dict[str, Any]]:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
    return _row_to_dict(row) if row else None


def list_projects(status: Optional[str] = None, search: Optional[str] = None) -> List[Dict[str, Any]]:
    query = "SELECT * FROM projects WHERE 1=1"
    params: List[Any] = []
    if status and status != "all":
        query += " AND status = ?"
        params.append(status)
    if search:
        query += " AND (title LIKE ? OR prompt LIKE ? OR moral LIKE ?)"
        like = f"%{search}%"
        params.extend([like, like, like])
    query += " ORDER BY created_at DESC"
    with get_conn() as conn:
        rows = conn.execute(query, params).fetchall()
    return [_row_to_dict(r) for r in rows]


def delete_project(project_id: str) -> bool:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        conn.commit()
    return cur.rowcount > 0
