# VoiceDesk backend — Linux container for Render, Railway, Fly.io, etc.
#
# Includes espeak-ng for pyttsx3 TTS on Linux (Windows uses SAPI5 natively).

FROM python:3.11-slim

# espeak-ng: speech engine pyttsx3 uses on Linux
RUN apt-get update && apt-get install -y --no-install-recommends \
    espeak-ng \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Render/Railway inject PORT; default 8000 for local docker runs
ENV PORT=8000

EXPOSE 8000

CMD uvicorn main:app --host 0.0.0.0 --port ${PORT}
