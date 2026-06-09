**VoiceDesk** is built with the full voice loop: mic → Whisper STT → Groq LLM → pyttsx3 TTS → playback.

## Project structure

```
voicedesk/
├── backend/          # FastAPI + Whisper + Groq + pyttsx3
└── frontend/         # React + TypeScript (Vite)
```

Every source file includes section comments explaining what it does.

## Voice pipeline

```mermaid
flowchart LR
    A[Hold mic button] --> B[MediaRecorder WebM]
    B --> C[POST /api/process-voice]
    C --> D[Whisper STT local]
    D --> E[Groq LLM free tier]
    E --> F[pyttsx3 TTS local]
    F --> G[Play /static/output.wav]
```

## How to run

### 1. Groq API key (free)

1. Sign up at [console.groq.com](https://console.groq.com)
2. Create an API key
3. Edit `voicedesk/backend/.env`:

```
GROQ_API_KEY=gsk_your_actual_key_here
```

### 2. Prerequisites

- **ffmpeg** — Whisper needs it to decode WebM audio  
  Install: `winget install ffmpeg` or download from [ffmpeg.org](https://ffmpeg.org)
- **Python 3.10+** and **Node.js 18+**

### 3. Backend

```powershell
cd C:\Users\Lenovo\Desktop\VoiceDesk\voicedesk\backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

First transcription downloads the Whisper `base` model (~150 MB).

### 4. Frontend

```powershell
cd C:\Users\Lenovo\Desktop\VoiceDesk\voicedesk\frontend
npm install
npm run dev
```

Open **http://localhost:5173**, hold the mic button, speak, release — transcript, AI reply, and TTS audio should appear.

## Verified locally

- Frontend TypeScript build passes
- Backend imports successfully
- pyttsx3 TTS writes audio (`static/test.wav`, ~86 KB)

## Notes

| Topic | Detail |
|--------|--------|
| **Groq model** | Spec listed `llama3-8b-8192`, which Groq decommissioned. Code uses **`llama-3.1-8b-instant`** (current free-tier replacement). |
| **TTS format** | pyttsx3 outputs **WAV**, not MP3. Audio is served at `/static/output.wav`. |
| **Temp files** | Uploads go to `backend/tmp/` (Windows-friendly vs `/tmp`). |
| **Cost** | Whisper and TTS run locally; only Groq LLM uses a free API key. |

## API endpoints

- `GET /` → `{"status": "ok"}`
- `GET /api/health` → Whisper + Groq status
- `POST /api/process-voice` → multipart `audio` field → `{ transcript, response, audio_url }`

If anything fails when you run it (ffmpeg, Groq key, mic permissions), say what you see and we can debug it.