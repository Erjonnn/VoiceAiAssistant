# VoiceDesk

VoiceDesk is an AI voice assistant web app. You speak into your microphone, the app transcribes your speech, sends it to an AI model, and plays back a spoken response.

Live demo: https://voicedesk2.netlify.app/

## What it does

- Records audio from your browser microphone
- Transcribes speech with local Whisper
- Sends the transcript to Groq for an AI response
- Generates spoken audio for the reply
- Plays the response directly in the browser

## Project structure

- `frontend/` - React + TypeScript app built with Vite
- `backend/` - FastAPI server that handles transcription, AI replies, and TTS

## Requirements

- Python 3.10 or newer
- Node.js 18 or newer
- A Groq API key

## Run locally

### 1. Backend

Create `backend/.env` and add your Groq key:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Then start the backend:

```powershell
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Frontend

In a second terminal, run:

```powershell
cd frontend
npm install
npm run dev
```

Open the app in your browser at `http://localhost:5173`.

## How to use

1. Open the app in your browser.
2. Allow microphone access when prompted.
3. Press and hold the mic button while speaking.
4. Release the button when you finish speaking.
5. Wait for the transcript, AI reply, and audio response.

## Notes

- The microphone works in production only over HTTPS.
- If you change the backend URL, update `VITE_API_URL` in the frontend build environment and rebuild the app.
- The first run may take longer because Whisper needs to download its model.

## License

MIT
