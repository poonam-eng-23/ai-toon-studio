"""AI Story Generator with free Ollama / Gemini support + rich built-in Panchatantra & Kids story engine."""
import json
import re
from typing import Any, Dict, List, Optional
import requests

from ..config import (
    CARTOON_STYLES,
    GEMINI_API_KEY,
    LANGUAGES,
    OLLAMA_MODEL,
    OLLAMA_URL,
    STORY_PROVIDER,
)


def _scene_count_for_duration(duration: int) -> int:
    if duration <= 15:
        return 3
    if duration <= 30:
        return 5
    return 7


def _extract_json(text: str) -> Optional[Dict[str, Any]]:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        return None
    try:
        return json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        return None


def _build_llm_prompt(prompt: str, style_name: str, duration: int, lang_name: str, category: str) -> str:
    n_scenes = _scene_count_for_duration(duration)
    per_scene = round(duration / n_scenes, 1)
    return f"""You are an expert children's animated cartoon writer.
Convert this idea into a complete {category} script for a {duration}-second cartoon video in {style_name} style.
Idea: "{prompt}"
Output Language for narration, dialogue, title, summary, and moral: {lang_name}.
Visual prompts and character visual_description MUST be in English for image generation.
Maintain strict character consistency: reuse exact clothing, colours, and appearance in every scene's visual_prompt.

Return ONLY valid JSON matching this schema:
{{
  "title": "Catchy story title",
  "summary": "2-sentence overview",
  "moral": "Clear heartwarming moral lesson",
  "music_mood": "playful|fairytale|village_flute|calm_lullaby|adventure",
  "characters": [
    {{
      "name": "Character name",
      "role": "Hero/Friend/Helper",
      "species": "kid/rabbit/crow/elephant/fairy/etc",
      "visual_description": "Consistent visual DNA: colors, outfit, ears, smile, accessories",
      "color_theme": "warm orange and teal"
    }}
  ],
  "scenes": [
    {{
      "scene_number": 1,
      "title": "Short scene title",
      "visual_prompt": "Detailed English cartoon scene prompt including consistent character appearance, setting, lighting, emotion",
      "narration": "1-2 short child-friendly sentences in {lang_name}",
      "dialogue": "Optional short character line in {lang_name}",
      "camera_motion": "zoom_in|zoom_out|pan_left|pan_right",
      "duration_seconds": {per_scene}
    }}
  ]
}}
Generate exactly {n_scenes} scenes."""


def _try_ollama(prompt: str, style: str, duration: int, language: str, category: str) -> Optional[Dict[str, Any]]:
    style_name = CARTOON_STYLES.get(style, CARTOON_STYLES["3d_cartoon"])["name"]
    lang_name = LANGUAGES.get(language, LANGUAGES["en"])["name"]
    try:
        resp = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": _build_llm_prompt(prompt, style_name, duration, lang_name, category),
                "stream": False,
                "format": "json",
            },
            timeout=45,
        )
        if resp.ok:
            raw = resp.json().get("response", "")
            data = _extract_json(raw)
            if data and data.get("scenes"):
                data["story_provider"] = f"ollama ({OLLAMA_MODEL})"
                return data
    except Exception:
        pass
    return None


def _try_gemini(prompt: str, style: str, duration: int, language: str, category: str) -> Optional[Dict[str, Any]]:
    if not GEMINI_API_KEY:
        return None
    style_name = CARTOON_STYLES.get(style, CARTOON_STYLES["3d_cartoon"])["name"]
    lang_name = LANGUAGES.get(language, LANGUAGES["en"])["name"]
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}"
    try:
        resp = requests.post(
            url,
            json={
                "contents": [{"parts": [{"text": _build_llm_prompt(prompt, style_name, duration, lang_name, category)}]}],
                "generationConfig": {"responseMimeType": "application/json"},
            },
            timeout=30,
        )
        if resp.ok:
            candidates = resp.json().get("candidates", [])
            if candidates:
                text = candidates[0]["content"]["parts"][0]["text"]
                data = _extract_json(text)
                if data and data.get("scenes"):
                    data["story_provider"] = "gemini-free"
                    return data
    except Exception:
        pass
    return None


def _extract_hero_info(prompt: str) -> Dict[str, str]:
    lower = prompt.lower()
    animal_map = [
        ("crow", "Kavi the Crow", "clever glossy black crow wearing a tiny red scarf"),
        ("elephant", "Gaju the Little Elephant", "cute sky-blue baby elephant with big ears and a marigold garland"),
        ("rabbit", "Chiku the Rabbit", "fluffy white rabbit with bright pink ears and a green vest"),
        ("bunny", "Chiku the Bunny", "adorable cream bunny wearing a yellow bowtie"),
        ("tortoise", "Tara the Tortoise", "smiling little tortoise with a painted emerald-and-gold shell"),
        ("lion", "Simba the Lion Cub", "friendly golden lion cub with a fluffy auburn mane"),
        ("monkey", "Minku the Monkey", "cheerful brown monkey wearing a bright orange cap"),
        ("deer", "Maya the Little Deer", "gentle spotted fawn wearing a tiny glowing bell"),
        ("firefly", "Lumi the Firefly", "tiny sparkling golden firefly with translucent shimmering wings"),
        ("raindrop", "Pip the Raindrop", "cheerful glowing blue raindrop with big expressive eyes"),
        ("fox", "Raju the Fox", "clever orange fox with a bushy white-tipped tail and blue kurta"),
        ("owl", "Ovi the Owl", "wise round brown owl wearing tiny golden spectacles"),
        ("sparrow", "Chidiya the Sparrow", "tiny joyful golden-brown sparrow with sky-blue wingtips"),
        ("woodcutter", "Arjun the Woodcutter", "kind young village woodcutter in a crisp saffron tunic and white dhoti"),
    ]
    for key, name, desc in animal_map:
        if key in lower:
            return {"name": name, "species": key, "desc": desc}

    # Try to find a capitalized name in the prompt
    words = re.findall(r"\b[A-Z][a-z]{2,12}\b", prompt)
    skip = {"The", "Once", "One", "A", "An", "In", "Story", "Indian", "Little", "Cute", "Village"}
    custom = [w for w in words if w not in skip]
    hero_name = custom[0] if custom else "Aarav"
    return {
        "name": hero_name,
        "species": "young hero",
        "desc": f"cheerful cute young cartoon kid named {hero_name} wearing a bright purple-and-yellow adventure outfit with big expressive eyes",
    }


def _pick_moral(prompt: str) -> str:
    lower = prompt.lower()
    if any(k in lower for k in ("honest", "truth", "lie", "axe")):
        return "Honesty and truthfulness always bring the greatest reward."
    if any(k in lower for k in ("share", "mango", "food", "friend", "kind")):
        return "Sharing with others multiplies joy and builds true friendship."
    if any(k in lower for k in ("crow", "water", "pebble", "clever", "smart", "think")):
        return "Patience and clever thinking can solve even the hardest problems."
    if any(k in lower for k in ("race", "tortoise", "slow", "fast", "steady")):
        return "Slow, steady effort wins over pride and hurry."
    if any(k in lower for k in ("tree", "water cycle", "rain", "earth", "nature", "plant")):
        return "Caring for nature keeps our wonderful world green and happy."
    if any(k in lower for k in ("help", "brave", "dark", "lost", "save", "firefly")):
        return "Even a small act of kindness can light up someone's whole world."
    return "Kindness, courage, and teamwork always lead to a happy ending."


def _builtin_story(prompt: str, style: str, duration: int, language: str, category: str) -> Dict[str, Any]:
    hero = _extract_hero_info(prompt)
    moral = _pick_moral(prompt)
    n_scenes = _scene_count_for_duration(duration)
    per_scene = round(duration / n_scenes, 1)
    style_meta = CARTOON_STYLES.get(style, CARTOON_STYLES["3d_cartoon"])
    suffix = style_meta["prompt_suffix"]

    setting = "a sunlit Indian village beside a mango grove and banyan tree" if style == "indian_village" else (
        "a sparkling enchanted fairytale valley with glowing flowers" if style in ("fairytale", "fantasy") else
        "a bright colorful sunlit meadow with cozy cottages and fluffy clouds"
    )

    music_mood = "village_flute" if style == "indian_village" else (
        "fairytale" if style in ("fairytale", "fantasy") else "playful"
    )

    clean_prompt = prompt.strip().rstrip(".")
    title = clean_prompt if len(clean_prompt) <= 46 else clean_prompt[:43].rsplit(" ", 1)[0] + "..."
    title = title[0].upper() + title[1:]

    characters = [
        {
            "name": hero["name"],
            "role": "Main Hero",
            "species": hero["species"],
            "visual_description": hero["desc"],
            "color_theme": "vibrant purple, gold, and teal",
        },
        {
            "name": "Mitu",
            "role": "Cheerful Friend",
            "species": "little bird",
            "visual_description": "adorable bright turquoise songbird with tiny rosy cheeks and cheerful sparkling eyes",
            "color_theme": "turquoise and sunny yellow",
        },
    ]

    # Build narrative arc based on requested scene count (3, 5, or 7)
    arc_templates = {
        3: [
            (
                "A Sunny Beginning",
                f"Wide establishing shot of {setting}. {hero['desc']} appears happily with Mitu the turquoise songbird. {clean_prompt}. {suffix}",
                f"Once upon a time, {clean_prompt}.",
                f"{hero['name']}: What a bright and wonderful morning!",
                "zoom_in",
            ),
            (
                "The Big Challenge",
                f"Medium shot of {hero['desc']} thinking carefully and trying a clever plan in {setting}, Mitu watching curiously nearby, dramatic warm sunlight. {suffix}",
                f"Soon, a tricky challenge appeared, but {hero['name']} stayed calm and thought of a clever, kind plan.",
                f"Mitu: Don't give up, {hero['name']}! You can do it!",
                "pan_right",
            ),
            (
                "A Happy Moral Ending",
                f"Joyful celebration shot of {hero['desc']} and Mitu smiling brightly in {setting}, floating sparkles and golden sunset glow. {suffix}",
                f"Everything worked out wonderfully! Remember: {moral}",
                f"{hero['name']}: Sharing kindness makes every day magical!",
                "zoom_out",
            ),
        ],
        5: [
            (
                "Once Upon a Time",
                f"Wide magical shot of {setting}. {hero['desc']} greets the morning sun happily. {suffix}",
                f"In a cheerful land, {clean_prompt}.",
                f"{hero['name']}: Hello, friends! Today feels special!",
                "zoom_in",
            ),
            (
                "A Curious Discovery",
                f"Close-up of {hero['desc']} discovering something surprising alongside Mitu the turquoise songbird in {setting}. {suffix}",
                f"While exploring, {hero['name']} noticed something that needed care and attention.",
                f"Mitu: Look over there! What should we do?",
                "pan_right",
            ),
            (
                "The Tricky Moment",
                f"Expressive medium shot of {hero['desc']} pausing thoughtfully, looking determined and brave in {setting}. {suffix}",
                f"At first it seemed difficult, and others wondered if it could be solved.",
                f"{hero['name']}: If I stay patient, I will find a way!",
                "zoom_in",
            ),
            (
                "A Clever Solution",
                f"Dynamic action shot of {hero['desc']} and Mitu working together joyfully in {setting}, warm bright light. {suffix}",
                f"With kindness and smart teamwork, {hero['name']} put a wonderful plan into action.",
                f"Mitu: Hooray! That worked like magic!",
                "pan_left",
            ),
            (
                "Lesson Learned",
                f"Heartwarming wide shot of {hero['desc']} celebrating happily with friends under a glowing golden sky in {setting}. {suffix}",
                f"Everyone smiled and celebrated together. Moral of the story: {moral}",
                f"{hero['name']}: Always remember to be kind and never give up!",
                "zoom_out",
            ),
        ],
        7: [
            (
                "Morning in the Valley",
                f"Panoramic establishing shot of {setting}, morning birds flying, warm golden rays. {suffix}",
                f"Every morning began with laughter and songs across the valley.",
                "",
                "zoom_in",
            ),
            (
                f"Meet {hero['name']}",
                f"Warm portrait shot of {hero['desc']} waving cheerfully to the viewer in {setting}. {suffix}",
                f"Here lives {hero['name']}. {clean_prompt}.",
                f"{hero['name']}: Let's go on a wonderful adventure!",
                "pan_right",
            ),
            (
                "The Unexpected Surprise",
                f"Medium shot of {hero['desc']} and Mitu the turquoise songbird looking amazed in {setting}. {suffix}",
                f"Suddenly, a surprising challenge appeared right on the path ahead.",
                f"Mitu: Oh my! How will we solve this?",
                "zoom_in",
            ),
            (
                "Thinking Wisely",
                f"Close-up of {hero['desc']} smiling as a bright glowing lightbulb idea sparks overhead in {setting}. {suffix}",
                f"Instead of worrying, {hero['name']} took a deep breath and thought wisely.",
                f"{hero['name']}: Patience always shows the smartest path!",
                "pan_left",
            ),
            (
                "Working Together",
                f"Lively action shot of {hero['desc']} and Mitu helping each other energetically in {setting}. {suffix}",
                f"Step by step, {hero['name']} and Mitu worked together with big smiles.",
                f"Mitu: Keep going, we are almost there!",
                "zoom_in",
            ),
            (
                "Victory & Smiles",
                f"Joyful medium shot of {hero['desc']} succeeding triumphantly as confetti sparkles shimmer in {setting}. {suffix}",
                f"At last, their effort succeeded and everyone cheered with pure joy!",
                f"{hero['name']}: We did it together!",
                "pan_right",
            ),
            (
                "The Golden Moral",
                f"Final golden-hour wide shot of {hero['desc']} and friends under a glowing rainbow sky in {setting}. {suffix}",
                f"And so they learned a lesson to treasure forever: {moral}",
                f"{hero['name']}: See you in our next animated story!",
                "zoom_out",
            ),
        ],
    }

    chosen = arc_templates.get(n_scenes, arc_templates[5])
    scenes = [
        {
            "scene_number": idx + 1,
            "title": sc_title,
            "visual_prompt": v_prompt,
            "narration": narr,
            "dialogue": dial,
            "camera_motion": motion,
            "duration_seconds": per_scene,
        }
        for idx, (sc_title, v_prompt, narr, dial, motion) in enumerate(chosen)
    ]

    return {
        "title": title,
        "summary": f"A heartwarming {duration}-second animated {category.lower()} featuring {hero['name']} and Mitu learning a timeless lesson.",
        "moral": moral,
        "style": style,
        "language": language,
        "duration": duration,
        "music_mood": music_mood,
        "story_provider": "builtin",
        "characters": characters,
        "scenes": scenes,
    }


def generate_story(
    prompt: str,
    style: str = "3d_cartoon",
    duration: int = 30,
    language: str = "en",
    category: str = "Kids Moral Story",
) -> Dict[str, Any]:
    """Generate a full cartoon story script using best available free provider."""
    provider = STORY_PROVIDER
    result: Optional[Dict[str, Any]] = None

    if provider in ("auto", "ollama"):
        result = _try_ollama(prompt, style, duration, language, category)

    if result is None and provider in ("auto", "gemini"):
        result = _try_gemini(prompt, style, duration, language, category)

    if result is None:
        result = _builtin_story(prompt, style, duration, language, category)

    # Normalize required fields safely
    result["style"] = style if style in CARTOON_STYLES else "3d_cartoon"
    result["language"] = language if language in LANGUAGES else "en"
    result["duration"] = duration
    result.setdefault("music_mood", "playful")
    result.setdefault("story_provider", "builtin")
    result.setdefault("characters", [])
    result.setdefault("scenes", [])
    return result
