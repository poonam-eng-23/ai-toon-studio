"""Pydantic schemas for AI TOON STUDIO API."""
from typing import List, Optional
from pydantic import BaseModel, Field


class CharacterProfile(BaseModel):
    name: str
    role: str = "Main Character"
    species: str = "character"
    visual_description: str
    color_theme: str = "vibrant"


class SceneItem(BaseModel):
    scene_number: int
    title: str
    visual_prompt: str
    narration: str
    dialogue: str = ""
    camera_motion: str = "zoom_in"
    duration_seconds: float = 5.0
    image_url: Optional[str] = None
    audio_url: Optional[str] = None


class StoryGenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=5, max_length=1500)
    style: str = "3d_cartoon"
    duration: int = Field(default=30, ge=15, le=60)
    language: str = "en"
    category: str = "Kids Moral Story"


class StoryGenerateResponse(BaseModel):
    title: str
    summary: str
    moral: str
    style: str
    language: str
    duration: int
    music_mood: str
    story_provider: str
    characters: List[CharacterProfile]
    scenes: List[SceneItem]


class VideoCreateRequest(BaseModel):
    prompt: str = Field(..., min_length=5, max_length=1500)
    title: Optional[str] = None
    style: str = "3d_cartoon"
    duration: int = Field(default=30, ge=15, le=60)
    aspect_ratio: str = "16:9"
    language: str = "en"
    music_mood: str = "playful"
    include_subtitles: bool = True
    include_music: bool = True
    # Optional pre-edited story from the AI Story Generator step
    story_title: Optional[str] = None
    summary: Optional[str] = None
    moral: Optional[str] = None
    characters: Optional[List[CharacterProfile]] = None
    scenes: Optional[List[SceneItem]] = None


class ProjectResponse(BaseModel):
    id: str
    title: str
    prompt: str
    summary: str
    moral: str
    style: str
    style_name: str
    language: str
    language_name: str
    duration: int
    aspect_ratio: str
    music_mood: str
    status: str
    progress: int
    stage_message: str
    error_message: Optional[str] = None
    video_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    story_provider: str = "builtin"
    image_provider: str = "local"
    tts_provider: str = "offline"
    seed: int = 42
    characters: List[CharacterProfile] = []
    scenes: List[SceneItem] = []
    created_at: str
    updated_at: str
