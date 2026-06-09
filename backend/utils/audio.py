"""
audio.py — Helpers for saving uploaded microphone recordings and cleaning up temp files.

Browsers record via MediaRecorder in WebM format by default (audio/webm), so we persist
uploads with a .webm extension to match what Whisper/ffmpeg expects.
"""

import os
from pathlib import Path

from fastapi import UploadFile

# Shared temp directory for inbound user audio before Whisper transcription.
TMP_DIR = Path(__file__).resolve().parent.parent / "tmp"
TMP_DIR.mkdir(parents=True, exist_ok=True)

# Default filename for browser-recorded WebM blobs.
INPUT_AUDIO_NAME = "input_audio.webm"


def save_upload(file: UploadFile) -> str:
    """
    Save an uploaded multipart audio file to disk and return its absolute path.

    MediaRecorder in Chrome/Firefox emits WebM containers; keeping the .webm
    extension helps downstream tools (Whisper via ffmpeg) detect the format.
    """
    dest = TMP_DIR / INPUT_AUDIO_NAME
    # Read the entire upload into memory then write once — fine for short voice clips.
    content = file.file.read()
    with open(dest, "wb") as out:
        out.write(content)
    return str(dest)


def cleanup(path: str) -> None:
    """
    Safely delete a temporary file if it exists.

    Ignores missing files and logs nothing — cleanup is best-effort after processing.
    """
    try:
        if path and os.path.isfile(path):
            os.remove(path)
    except OSError:
        # Non-fatal: temp files can be purged manually if deletion fails.
        pass
