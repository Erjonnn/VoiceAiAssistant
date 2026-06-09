"""
transcriber.py — Local speech-to-text using OpenAI Whisper (runs fully offline on CPU).

No OpenAI API key is required; the openai-whisper package downloads weights once
and transcribes audio files locally.
"""

import whisper

from utils.ffmpeg_setup import ensure_ffmpeg

# Load the Whisper model once at import time so every request reuses the same weights.
# Reloading per request would add 5–15+ seconds of startup latency on CPU.
# "base" is a good balance: ~74M parameters, reasonable accuracy, modest RAM/CPU use.
_model = None


def _get_model():
    """Lazy singleton — defer heavy load until first transcription."""
    global _model
    if _model is None:
        _model = whisper.load_model("base")
    return _model


def transcribe(audio_path: str) -> str:
    """
    Transcribe an audio file at `audio_path` and return the recognized text.

    Whisper accepts common formats (wav, mp3, webm, etc.) as long as ffmpeg is available.
    """
    # Bundle or locate ffmpeg before Whisper shells out (fixes WinError 2 on Windows).
    ensure_ffmpeg()
    model = _get_model()
    result = model.transcribe(audio_path)
    # result["text"] may include leading/trailing whitespace from the decoder.
    return result["text"].strip()
