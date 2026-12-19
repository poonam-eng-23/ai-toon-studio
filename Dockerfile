# Multi-stage Dockerfile: Builds React + Vite frontend AND runs FastAPI + FFmpeg backend on ONE public URL (port 7860)

# Stage 1: Build React + Vite Frontend
FROM node:20-alpine AS frontend-builder
WORKDIR /frontend
COPY frontend/package.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# Stage 2: Production Python FastAPI + FFmpeg + Built Frontend
FROM python:3.11-slim

# Install FFmpeg and fonts (DejaVu + Noto for English & Indian language subtitles)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    fonts-dejavu-core \
    fonts-noto-core \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user (required by Hugging Face Spaces)
RUN useradd -m -u 1000 user
USER user

ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /home/user/app

# Install backend dependencies
COPY --chown=user backend/requirements.txt ./
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy backend source code
COPY --chown=user backend/app ./app

# Copy built React frontend from Stage 1 into ./static
COPY --from=frontend-builder --chown=user /frontend/dist ./static

# Create writable storage directories for SQLite & generated videos
RUN mkdir -p storage/videos storage/scenes storage/audio storage/music storage/temp

# Hugging Face Spaces routes public traffic to port 7860
EXPOSE 7860

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
