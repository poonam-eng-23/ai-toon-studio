# AI TOON STUDIO

Turn your imagination into animated cartoon videos — especially children's moral stories, educational cartoons, and Panchatantra-style original stories — with **100% free and open-source tools**.

No paid website-builder credits. No mandatory subscriptions. No video-editing skills required.

---

## Features

- **One-Prompt Cartoon Video Generator**: Type a simple idea and automatically generate a complete story, scene-by-scene script, character descriptions, narration, dialogue, moral, cartoon visuals, voice narration, subtitles, background music, and an assembled MP4 video.
- **7 Cartoon Animation Styles**:
  1. 3D Cartoon Animation
  2. Fairytale Animation
  3. Cute Children's Cartoon
  4. Storybook Animation
  5. 2D Cartoon
  6. Fantasy Animation
  7. Indian Village Cartoon Style
- **Durations & Aspect Ratios**: 15s, 30s, or 60s · `16:9` (YouTube), `9:16` (Shorts/Reels), `1:1` (Square).
- **Voice & Subtitles in 12+ Languages**: English, Hindi, Kannada, Marathi, Tamil, Telugu, Malayalam, Bengali, Gujarati, Punjabi, Urdu, and Odia (using free `edge-tts` Microsoft Neural Voices with `gTTS` fallback).
- **Character Consistency**: Generates a locked Character Bible (visual DNA + consistent seed) reused across every scene prompt.
- **100% Honest Free Pipeline**:
  - **Story Engine**: Built-in structured story & Panchatantra moral engine (works offline), plus optional free **Ollama** (local LLM), **Hugging Face**, or **Gemini Free Tier** via `.env`.
  - **Image Engine**: Free **Pollinations.ai** (no API key required) + optional Hugging Face Inference API + built-in **Pillow procedural cartoon illustration fallback** so generation never crashes even offline.
  - **Audio Engine**: Free **edge-tts** neural narration + **gTTS** fallback + built-in **royalty-free procedural music synthesizer** (5 moods).
  - **Video Assembly**: **FFmpeg** with smooth Ken Burns zoom/pan animation, crossfade transitions, stylized subtitle overlays, and ducked background music mixing.
- **Video Library Dashboard**: Play, inspect full script/characters/moral, download MP4, check generation status, filter by style/language, and delete videos (stored in SQLite).

---

## Folder Structure

```text
ai-toon-studio/
├── README.md
├── .env.example
├── setup_windows.bat
├── run_windows.bat
├── backend/
│   ├── requirements.txt
│   └── app/
│       ├── __init__.py
│       ├── main.py
│       ├── config.py
│       ├── database.py
│       ├── models.py
│       └── services/
│           ├── __init__.py
│           ├── story_generator.py
│           ├── image_generator.py
│           ├── tts_generator.py
│           ├── music_generator.py
│           ├── video_assembler.py
│           └── pipeline.py
└── frontend/
    ├── package.json
    ├── vite.config.js
    ├── index.html
    └── src/
        ├── main.jsx
        ├── index.css
        ├── api.js
        ├── data/constants.js
        ├── components/
        │   ├── Navbar.jsx
        │   ├── HeroSection.jsx
        │   ├── FeaturesSection.jsx
        │   ├── StylesGallery.jsx
        │   └── VideoPlayerModal.jsx
        └── pages/
            ├── HomePage.jsx
            ├── StudioPage.jsx
            └── LibraryPage.jsx
```

---

## Windows Installation Guide (Beginner-Friendly)

### Step 1: Install Prerequisites
1. **Python 3.10+**: Download from https://www.python.org/downloads/ (IMPORTANT: Check **"Add Python to PATH"** during installation).
2. **Node.js 18+ (LTS)**: Download from https://nodejs.org/
3. **FFmpeg**: Open **Command Prompt (cmd)** or **PowerShell** and run:
   ```cmd
   winget install Gyan.FFmpeg
   ```
   Close and reopen your terminal, then verify all three tools:
   ```cmd
   python --version
   node --version
   ffmpeg -version
   ```

### Step 2: One-Click Setup (Recommended)
Double-click **`setup_windows.bat`** inside the `ai-toon-studio` folder.

Or run manually in Command Prompt:
```cmd
cd ai-toon-studio
python -m venv backend\.venv
backend\.venv\Scripts\activate
pip install -r backend\requirements.txt
cd frontend
npm install
cd ..
```

### Step 3: Run the Website
Double-click **`run_windows.bat`**.

It will automatically:
- Start the FastAPI backend at `http://localhost:8000`
- Start the React + Vite frontend at `http://localhost:5173`
- Open your browser to `http://localhost:5173`

Or run manually in **two separate terminals**:
- **Terminal 1 (Backend):**
  ```cmd
  cd ai-toon-studio\backend
  .venv\Scripts\activate
  uvicorn app.main:app --reload --port 8000
  ```
- **Terminal 2 (Frontend):**
  ```cmd
  cd ai-toon-studio\frontend
  npm run dev
  ```

---

## Testing Video Generation

1. Open `http://localhost:5173` in your browser.
2. Click any example prompt on the Home Page (or open **Create Studio**).
3. Select a **Style** (e.g., *Indian Village Cartoon Style*), **Duration** (*15s*), **Aspect Ratio** (*16:9*), and **Language** (*English*, *Hindi*, or *Kannada*).
4. Click **Generate Story Script** (optional — to inspect/edit scenes first) or click **Generate Cartoon Video** directly.
5. Watch the live progress bar (`Story → Characters → Scenes → Voice → Music → FFmpeg Assembly`).
6. When complete, preview the video inline, download the `.mp4`, or open **Library** to manage all generated videos.

---

## Optional: Upgrade AI Quality for Free

Copy `.env.example` to `backend/.env` to enable optional free providers:
- **Ollama (100% Free Local LLM)**: Install from https://ollama.com, run `ollama pull llama3.2`, set `OLLAMA_ENABLED=true`.
- **Hugging Face Free Inference**: Add your free token from https://huggingface.co/settings/tokens to `HF_API_TOKEN`.
- **Google Gemini Free Tier**: Add a free key from Google AI Studio to `GEMINI_API_KEY`.

Without any API keys, AI TOON STUDIO still works out of the box using Pollinations.ai + `edge-tts` + procedural music + built-in story engine + FFmpeg!

---

## Free Hosting & Deployment Options

| Part | Recommended Free Host | Notes |
| :--- | :--- | :--- |
| **Frontend** (`frontend/`) | **Vercel** or **Netlify** or **Cloudflare Pages** | Build command: `npm run build`, Output: `dist`, set `VITE_API_URL` to your backend URL. |
| **Backend** (`backend/`) | **Render (Free)**, **Railway (Trial)**, or **Hugging Face Spaces (Docker, 16GB RAM free)** | Ensure FFmpeg is installed in the container. |
| **Database** | SQLite (built-in) or **Turso / Supabase (Free Tier)** | For persistent production hosting, switch SQLite file path to a mounted volume or Postgres. |

> **Honest Free-Tier Note:** Free serverless hosts sleep when idle and have limited CPU/RAM for FFmpeg encoding. For fastest video rendering with zero limits, running locally on Windows (using `run_windows.bat`) or deploying the backend on a **Hugging Face Docker Space** works best.
