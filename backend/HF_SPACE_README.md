---
title: AI Toon Studio API
emoji: 🎬
colorFrom: purple
colorTo: pink
sdk: docker
app_port: 7860
pinned: false
---

# AI TOON STUDIO — Backend API

Free, open-source FastAPI + FFmpeg backend for **AI TOON STUDIO**.

- Health check: `/api/health`
- Interactive API docs: `/docs`
- Video creation & library endpoints: `/api/stories/generate`, `/api/videos`

Set optional Secrets in your Space **Settings → Variables and secrets**:
- `CORS_ORIGINS`: your deployed frontend URL (e.g. `https://your-app.vercel.app`)
- `HF_API_TOKEN` *(optional)*: free Hugging Face Inference token for higher-quality scene generation
- `GEMINI_API_KEY` *(optional)*: free Google AI Studio key for richer story scripts
