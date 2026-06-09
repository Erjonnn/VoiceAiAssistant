"""
main.py — FastAPI application entry point for VoiceDesk.

Run locally:  uvicorn main:app --reload --host 0.0.0.0 --port 8000
Run in cloud:  uvicorn main:app --host 0.0.0.0 --port $PORT
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from routes.voice import router as voice_router
from utils.ffmpeg_setup import ensure_ffmpeg

load_dotenv()

# Comma-separated list of frontend URLs allowed to call this API (CORS).
# Example: http://localhost:5173,https://voicedesk.netlify.app
_default_origins = "http://localhost:5173"
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", _default_origins).split(",")
    if origin.strip()
]

# ---------------------------------------------------------------------------
# Application instance
# ---------------------------------------------------------------------------
app = FastAPI(
    title="VoiceDesk API",
    description="AI Voice Support Agent — local STT/TTS + Groq LLM",
    version="1.0.0",
)

# ---------------------------------------------------------------------------
# CORS — allow the Vite dev server (React) to call this API from the browser.
# Without CORS headers, fetch() from http://localhost:5173 would be blocked.
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Static files — serve pyttsx3-generated TTS audio so the frontend can play it.
# Files land in backend/static/ (e.g. output.wav) and are exposed at /static/...
# ---------------------------------------------------------------------------
STATIC_DIR = Path(__file__).resolve().parent / "static"
STATIC_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# ---------------------------------------------------------------------------
# API routes — voice pipeline lives under /api prefix.
# ---------------------------------------------------------------------------
app.include_router(voice_router, prefix="/api", tags=["voice"])


@app.on_event("startup")
async def startup_ffmpeg():
    """Wire bundled ffmpeg into PATH before the first voice request."""
    ensure_ffmpeg()


@app.get("/")
async def root_health():
    """Root health check for load balancers and quick smoke tests."""
    return {"status": "ok"}
