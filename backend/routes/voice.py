"""
voice.py — Voice pipeline REST endpoints.

POST /api/process-voice: upload audio → STT → LLM → TTS → JSON + audio URL
GET  /api/health:         service readiness probe
"""

from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from services.llm import get_response
from services.transcriber import _get_model, transcribe
from services.tts import speak
from utils.audio import cleanup, save_upload
from utils.ffmpeg_setup import ffmpeg_status

router = APIRouter()

# Directory where pyttsx3 writes synthesized speech; served via /static in main.py.
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
STATIC_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_AUDIO = STATIC_DIR / "output.wav"


@router.get("/health")
async def health():
    """
    Lightweight health check for the voice subsystem.

    Verifies Whisper is loadable and Groq client can be constructed (key present).
    """
    whisper_status = "loaded"
    groq_status = "connected"
    ffmpeg_ok = ffmpeg_status()
    try:
        _get_model()
    except Exception:
        whisper_status = "error"
    try:
        from services.llm import _get_client

        _get_client()
    except Exception:
        groq_status = "disconnected"

    return {
        "status": "healthy",
        "whisper": whisper_status,
        "groq": groq_status,
        "ffmpeg": ffmpeg_ok,
    }


@router.post("/process-voice")
async def process_voice(audio: UploadFile = File(...)):
    """
    Full voice loop in one request:

    1. Save uploaded browser recording to temp storage
    2. Transcribe with local Whisper
    3. Generate reply with Groq LLM
    4. Synthesize speech with pyttsx3
    5. Return transcript, text response, and URL to play audio
    """
    input_path: str | None = None
    try:
        # Step 1 — persist multipart upload (WebM from MediaRecorder).
        input_path = save_upload(audio)

        # Step 2 — local STT; no external API cost.
        transcript = transcribe(input_path)
        if not transcript:
            raise HTTPException(status_code=400, detail="Could not transcribe audio.")

        # Step 3 — Groq LLM produces a short conversational answer.
        try:
            response_text = get_response(transcript)
        except ValueError as exc:
            raise HTTPException(status_code=500, detail=str(exc)) from exc
        except Exception as exc:
            raise HTTPException(
                status_code=502,
                detail=f"LLM request failed: {exc}",
            ) from exc

        # Step 4 — local TTS writes WAV to static folder for browser playback.
        speak(response_text, str(OUTPUT_AUDIO))

        # Step 5 — JSON payload; frontend plays audio_url via <audio> or fetch.
        return {
            "transcript": transcript,
            "response": response_text,
            "audio_url": "/static/output.wav",
        }
    except HTTPException:
        raise
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=500,
            detail=(
                "ffmpeg not found — required for speech-to-text. "
                "Restart the backend after running: pip install imageio-ffmpeg"
            ),
        ) from exc
    except OSError as exc:
        if getattr(exc, "winerror", None) == 2 or exc.errno == 2:
            raise HTTPException(
                status_code=500,
                detail=(
                    "ffmpeg not found — required to decode microphone audio. "
                    "Run: pip install imageio-ffmpeg then restart uvicorn."
                ),
            ) from exc
        raise HTTPException(
            status_code=500,
            detail=f"Voice processing failed: {exc}",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Voice processing failed: {exc}",
        ) from exc
    finally:
        # Remove temp input so /tmp does not grow unbounded.
        if input_path:
            cleanup(input_path)
