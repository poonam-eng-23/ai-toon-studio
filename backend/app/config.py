"""Configuration, cartoon styles, languages, story templates, and paths."""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

STORAGE_DIR = BASE_DIR / "storage"
VIDEOS_DIR = STORAGE_DIR / "videos"
SCENES_DIR = STORAGE_DIR / "scenes"
AUDIO_DIR = STORAGE_DIR / "audio"
MUSIC_DIR = STORAGE_DIR / "music"
TEMP_DIR = STORAGE_DIR / "temp"
DB_PATH = STORAGE_DIR / "ai_toon_studio.db"

for _d in (STORAGE_DIR, VIDEOS_DIR, SCENES_DIR, AUDIO_DIR, MUSIC_DIR, TEMP_DIR):
    _d.mkdir(parents=True, exist_ok=True)

# Optional provider env settings
IMAGE_PROVIDER = os.getenv("IMAGE_PROVIDER", "auto").lower()
HF_API_TOKEN = os.getenv("HF_API_TOKEN", "").strip()
HF_IMAGE_MODEL = os.getenv("HF_IMAGE_MODEL", "black-forest-labs/FLUX.1-schnell").strip()

STORY_PROVIDER = os.getenv("STORY_PROVIDER", "auto").lower()
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2").strip()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

TTS_PROVIDER = os.getenv("TTS_PROVIDER", "auto").lower()
CORS_ORIGINS = [
    o.strip()
    for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
    if o.strip()
]

# 7 Cartoon Animation Styles
CARTOON_STYLES = {
    "3d_cartoon": {
        "id": "3d_cartoon",
        "name": "3D Cartoon Animation",
        "description": "Pixar/DreamWorks-inspired glossy 3D characters, warm rim lighting, expressive faces.",
        "prompt_suffix": "3D animated cartoon movie still, soft volumetric lighting, expressive cute characters, rich textures, Pixar style render, vibrant colors, crisp focus",
        "palette": [(99, 102, 241), (168, 85, 247), (236, 72, 153), (254, 215, 170)],
        "accent": "#8b5cf6",
    },
    "fairytale": {
        "id": "fairytale",
        "name": "Fairytale Animation",
        "description": "Enchanted castles, glowing fireflies, dreamy pastel skies, and magical storybook charm.",
        "prompt_suffix": "enchanted fairytale animation style, magical glowing dust, dreamy pastel sky, whimsical castle and forest, soft painterly glow, charming characters",
        "palette": [(129, 140, 248), (244, 114, 182), (253, 224, 71), (224, 242, 254)],
        "accent": "#ec4899",
    },
    "cute_kids": {
        "id": "cute_kids",
        "name": "Cute Children's Cartoon",
        "description": "Rounded chibi characters, bright cheerful colours, playful shapes for young kids.",
        "prompt_suffix": "cute children's cartoon illustration, adorable rounded chibi characters, bright cheerful pastel palette, soft outlines, joyful kids show aesthetic",
        "palette": [(56, 189, 248), (250, 204, 21), (251, 146, 60), (134, 239, 172)],
        "accent": "#38bdf8",
    },
    "storybook": {
        "id": "storybook",
        "name": "Storybook Animation",
        "description": "Classic hand-painted watercolour picture book textures with warm golden lighting.",
        "prompt_suffix": "warm watercolour children's picture book illustration, hand-painted gouache texture, soft pencil edges, cozy golden hour lighting, classic storybook art",
        "palette": [(245, 158, 11), (217, 119, 6), (254, 243, 199), (16, 185, 129)],
        "accent": "#f59e0b",
    },
    "2d_cartoon": {
        "id": "2d_cartoon",
        "name": "2D Cartoon",
        "description": "Crisp vector cel-shaded animation with bold lines, lively poses, and Saturday-morning energy.",
        "prompt_suffix": "clean 2D cel-shaded cartoon animation frame, crisp bold outlines, flat vibrant colors, dynamic cute character poses, TV cartoon aesthetic",
        "palette": [(59, 130, 246), (239, 68, 68), (250, 204, 21), (167, 243, 208)],
        "accent": "#3b82f6",
    },
    "fantasy": {
        "id": "fantasy",
        "name": "Fantasy Animation",
        "description": "Epic magical worlds, floating islands, glowing crystals, and heroic young adventurers.",
        "prompt_suffix": "epic colorful fantasy animation scene, glowing magical crystals, lush enchanted mountains, dramatic sky lighting, friendly young heroes, high detail",
        "palette": [(76, 29, 149), (14, 165, 233), (236, 72, 153), (196, 181, 253)],
        "accent": "#6366f1",
    },
    "indian_village": {
        "id": "indian_village",
        "name": "Indian Village Cartoon Style",
        "description": "Vibrant banyan trees, terracotta huts, marigold garlands, mango groves, and Panchatantra warmth.",
        "prompt_suffix": "vibrant Indian village cartoon animation, warm sunlit mango grove, cozy mud huts with terracotta roofs, marigold flowers, banyan tree, colorful traditional attire, joyful Panchatantra storybook feel",
        "palette": [(249, 115, 22), (234, 179, 8), (34, 197, 94), (254, 215, 170)],
        "accent": "#f97316",
    },
}

# Supported Languages with free edge-tts Neural Voices + gTTS fallback codes
LANGUAGES = {
    "en": {
        "code": "en",
        "name": "English",
        "native_name": "English",
        "edge_voice": "en-IN-NeerjaNeural",
        "edge_voice_alt": "en-US-AriaNeural",
        "gtts_code": "en",
    },
    "hi": {
        "code": "hi",
        "name": "Hindi",
        "native_name": "हिन्दी",
        "edge_voice": "hi-IN-SwaraNeural",
        "edge_voice_alt": "hi-IN-MadhurNeural",
        "gtts_code": "hi",
    },
    "kn": {
        "code": "kn",
        "name": "Kannada",
        "native_name": "ಕನ್ನಡ",
        "edge_voice": "kn-IN-SapnaNeural",
        "edge_voice_alt": "kn-IN-GaganNeural",
        "gtts_code": "kn",
    },
    "mr": {
        "code": "mr",
        "name": "Marathi",
        "native_name": "मराठी",
        "edge_voice": "mr-IN-AarohiNeural",
        "edge_voice_alt": "mr-IN-ManoharNeural",
        "gtts_code": "mr",
    },
    "ta": {
        "code": "ta",
        "name": "Tamil",
        "native_name": "தமிழ்",
        "edge_voice": "ta-IN-PallaviNeural",
        "edge_voice_alt": "ta-IN-ValluvarNeural",
        "gtts_code": "ta",
    },
    "te": {
        "code": "te",
        "name": "Telugu",
        "native_name": "తెలుగు",
        "edge_voice": "te-IN-ShrutiNeural",
        "edge_voice_alt": "te-IN-MohanNeural",
        "gtts_code": "te",
    },
    "ml": {
        "code": "ml",
        "name": "Malayalam",
        "native_name": "മലയാളം",
        "edge_voice": "ml-IN-SobhanaNeural",
        "edge_voice_alt": "ml-IN-MidhunNeural",
        "gtts_code": "ml",
    },
    "bn": {
        "code": "bn",
        "name": "Bengali",
        "native_name": "বাংলা",
        "edge_voice": "bn-IN-TanishaaNeural",
        "edge_voice_alt": "bn-IN-BashkarNeural",
        "gtts_code": "bn",
    },
    "gu": {
        "code": "gu",
        "name": "Gujarati",
        "native_name": "ગુજરાતી",
        "edge_voice": "gu-IN-DhwaniNeural",
        "edge_voice_alt": "gu-IN-NiranjanNeural",
        "gtts_code": "gu",
    },
    "pa": {
        "code": "pa",
        "name": "Punjabi",
        "native_name": "ਪੰਜਾਬੀ",
        "edge_voice": "pa-IN-OjasNeural",
        "edge_voice_alt": "pa-IN-VaaniNeural",
        "gtts_code": "pa",
    },
    "ur": {
        "code": "ur",
        "name": "Urdu",
        "native_name": "اردو",
        "edge_voice": "ur-IN-GulNeural",
        "edge_voice_alt": "ur-IN-SalmanNeural",
        "gtts_code": "ur",
    },
    "or": {
        "code": "or",
        "name": "Odia",
        "native_name": "ଓଡ଼ିଆ",
        "edge_voice": "en-IN-NeerjaNeural",
        "edge_voice_alt": "en-IN-NeerjaNeural",
        "gtts_code": "en",
    },
}

ASPECT_RATIOS = {
    "16:9": {"width": 1280, "height": 720, "label": "16:9 Landscape (YouTube)"},
    "9:16": {"width": 720, "height": 1280, "label": "9:16 Vertical (Shorts & Reels)"},
    "1:1": {"width": 720, "height": 720, "label": "1:1 Square (Instagram & Feed)"},
}

DURATIONS = [15, 30, 60]

MUSIC_MOODS = {
    "playful": {"id": "playful", "name": "Playful Marimba"},
    "fairytale": {"id": "fairytale", "name": "Fairytale Music Box"},
    "village_flute": {"id": "village_flute", "name": "Peaceful Village Breeze"},
    "calm_lullaby": {"id": "calm_lullaby", "name": "Warm Bedtime Lullaby"},
    "adventure": {"id": "adventure", "name": "Cheerful Adventure"},
}

STORY_TEMPLATES = [
    {
        "id": "panchatantra_crow",
        "category": "Panchatantra-Style",
        "title": "The Clever Crow & the Clay Pot",
        "prompt": "A thirsty crow named Kavi in a sunny Indian village discovers a clay pot with very little water and drops colorful pebbles inside until the water rises.",
        "style": "indian_village",
        "music_mood": "village_flute",
        "moral": "Where there is a will and patience, clever thinking always finds a way.",
    },
    {
        "id": "honest_woodcutter",
        "category": "Kids Moral Story",
        "title": "The Honest Woodcutter",
        "prompt": "A kind woodcutter named Arjun loses his iron axe in a sparkling forest river. A river fairy offers him golden and silver axes, but he honestly chooses only his own.",
        "style": "fairytale",
        "music_mood": "fairytale",
        "moral": "Honesty is always rewarded more than greed.",
    },
    {
        "id": "sharing_elephant",
        "category": "Kids Moral Story",
        "title": "Gaju the Little Elephant Learns to Share",
        "prompt": "Gaju the playful baby elephant finds a basket of sweet mangoes in the jungle and learns that sharing with his rabbit and monkey friends brings twice the joy.",
        "style": "3d_cartoon",
        "music_mood": "playful",
        "moral": "Happiness multiplies when you share what you have with others.",
    },
    {
        "id": "water_cycle_adventure",
        "category": "Educational Cartoon",
        "title": "Pip the Raindrop's Journey",
        "prompt": "Pip, a smiling little raindrop, travels from a sunny blue ocean up into a fluffy cloud, rains down onto a green farm, and teaches kids how the water cycle works.",
        "style": "cute_kids",
        "music_mood": "adventure",
        "moral": "Every drop of water is precious and helps our Earth stay green.",
    },
    {
        "id": "tortoise_hare_remake",
        "category": "Panchatantra-Style",
        "title": "Tara the Tortoise's Steady Race",
        "prompt": "Fast rabbit Rocky laughs at slow tortoise Tara before a forest race. Rocky naps under a banyan tree while Tara keeps walking steadily to cross the finish line.",
        "style": "storybook",
        "music_mood": "playful",
        "moral": "Slow, steady effort beats overconfidence every single time.",
    },
    {
        "id": "starlight_firefly",
        "category": "Fantasy Adventure",
        "title": "Lumi the Brave Little Firefly",
        "prompt": "Lumi, a tiny firefly with a dimmer glow than the others, guides a lost baby deer safely home through the magical glowing night forest.",
        "style": "fantasy",
        "music_mood": "calm_lullaby",
        "moral": "Even the smallest light can make a big difference in someone's life.",
    },
]
