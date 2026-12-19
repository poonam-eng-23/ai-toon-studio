FROM python:3.11-slim

# Install FFmpeg and fonts (DejaVu + Noto for English & Indian language subtitles)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    fonts-dejavu-core \
    fonts-noto-core \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd -m -u 1000 user
USER user

ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=10000

WORKDIR /home/user/app

# Install Python dependencies
COPY --chown=user requirements.txt ./
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy backend source code
COPY --chown=user app ./app

# Ensure writable storage directories exist for SQLite & generated videos
RUN mkdir -p storage/videos storage/scenes storage/audio storage/music storage/temp

# Render injects $PORT (default 10000); other hosts can override PORT=7860
EXPOSE 10000

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-10000}"]
