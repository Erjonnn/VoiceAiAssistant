# VoiceDesk

AI voice support agent — speak into your mic, get a spoken AI reply. No paid OpenAI or ElevenLabs subscriptions.

**Pipeline:** Browser mic → local Whisper STT → Groq LLM (free tier) → local pyttsx3 TTS → audio playback.

```
voicedesk/
├── backend/     FastAPI + Whisper + Groq + pyttsx3
├── frontend/    React + TypeScript (Vite)
├── netlify.toml Netlify config (frontend only)
└── render.yaml  Optional Render blueprint (backend)
```

---

## Can I host everything on Netlify?

**No — not the full app.** Netlify is great for static sites and serverless functions, but VoiceDesk’s backend needs:

| Requirement | Why Netlify alone fails |
|-------------|-------------------------|
| **Whisper** (~150 MB model, CPU/RAM heavy) | Serverless functions timeout (10–26 s) and have tight memory limits |
| **pyttsx3** (OS speech engine) | Needs a real Linux/Windows process, not a short-lived function |
| **Long requests** | One voice turn can take 15–60 seconds on CPU |

**Recommended split:**

| Part | Host | Cost |
|------|------|------|
| **Frontend** (React UI) | [Netlify](https://netlify.com) | Free |
| **Backend** (FastAPI + ML) | [Render](https://render.com), [Railway](https://railway.app), or a VPS | ~$7+/mo for enough RAM |

The mic also requires **HTTPS** in production (browsers block `getUserMedia` on plain HTTP, except localhost). Netlify provides HTTPS automatically.

---

## Run locally

### 1. Groq API key (free)

1. Sign up at [console.groq.com](https://console.groq.com)
2. Create an API key
3. Copy `backend/.env.example` → `backend/.env` and set:

```env
GROQ_API_KEY=gsk_your_actual_key_here
```

### 2. Prerequisites

- **Python 3.10+** and **Node.js 18+**
- **ffmpeg** — bundled automatically via `imageio-ffmpeg` (no manual install required after `pip install`)

### 3. Backend

```powershell
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

First transcription downloads the Whisper `base` model (~150 MB).

### 4. Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**, hold the mic button, speak, and release.

### 5. Health check

- Backend: http://localhost:8000/api/health  
  Expect `"ffmpeg": "available"`, `"groq": "connected"`.

---

## Deploy to the cloud (step by step)

This guide uses **GitHub + Render (backend) + Netlify (frontend)**. You can swap Render for Railway or a VPS using the same Dockerfile.

### Overview

```mermaid
flowchart LR
    User[User browser HTTPS] --> Netlify[Netlify - React UI]
    Netlify -->|VITE_API_URL| Render[Render - FastAPI]
    Render --> Groq[Groq API]
    Render --> Whisper[Whisper CPU]
    Render --> TTS[pyttsx3 / espeak]
```

---

### Step 1 — Push code to GitHub

1. Create a repo on [github.com](https://github.com/new) (e.g. `voicedesk`).
2. From the `voicedesk` folder (this README’s directory):

```powershell
git init
git add .
git commit -m "Initial VoiceDesk app"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/voicedesk.git
git push -u origin main
```

> Do **not** commit `backend/.env` — it is in `.gitignore`.

---

### Step 2 — Deploy the backend on Render

1. Go to [render.com](https://render.com) and sign up (GitHub login works).
2. Click **New +** → **Web Service**.
3. Connect your GitHub repo.
4. Configure:

| Setting | Value |
|---------|--------|
| **Name** | `voicedesk-api` |
| **Region** | Closest to you |
| **Branch** | `main` |
| **Root Directory** | `backend` |
| **Runtime** | **Docker** |
| **Instance type** | **Starter (512 MB)** may work; **Standard (2 GB)** is safer for Whisper |

5. Under **Environment Variables**, add:

| Key | Value |
|-----|--------|
| `GROQ_API_KEY` | Your Groq key (`gsk_...`) |
| `ALLOWED_ORIGINS` | `https://YOUR-SITE.netlify.app` (update after Step 3) |
| `PYTHONUNBUFFERED` | `1` |

6. Click **Create Web Service**.
7. Wait for the Docker build (10–20 min first time — installs PyTorch + Whisper).
8. Copy your live URL, e.g. `https://voicedesk-api.onrender.com`.
9. Test: open `https://voicedesk-api.onrender.com/api/health` in a browser.

**Render free tier notes:**

- Service **spins down** after inactivity → first request may take 30–60 s.
- 512 MB RAM can cause Whisper to crash — upgrade to **Starter ($7/mo)** or higher if you see OOM errors.

**Alternative — Railway:**

1. [railway.app](https://railway.app) → New Project → Deploy from GitHub.
2. Set root to `backend`, use the Dockerfile.
3. Add the same env vars. Railway sets `PORT` automatically.

---

### Step 3 — Deploy the frontend on Netlify

1. Go to [netlify.com](https://netlify.com) and sign up.
2. **Add new site** → **Import an existing project** → GitHub → select your repo.
3. Build settings (also in `netlify.toml` at repo root):

| Setting | Value |
|---------|--------|
| **Base directory** | `frontend` |
| **Build command** | `npm run build` |
| **Publish directory** | `frontend/dist` |

4. **Environment variables** → add:

| Key | Value |
|-----|--------|
| `VITE_API_URL` | `https://voicedesk-api.onrender.com` (your Render URL, no trailing slash) |

5. Click **Deploy site**.
6. Netlify gives you a URL like `https://random-name.netlify.app`. Rename it under **Domain management** if you like.

---

### Step 4 — Connect frontend and backend (CORS)

1. In **Render** → your service → **Environment**:
2. Set `ALLOWED_ORIGINS` to your exact Netlify URL:

```env
ALLOWED_ORIGINS=https://your-app.netlify.app
```

For multiple origins (local + prod):

```env
ALLOWED_ORIGINS=http://localhost:5173,https://your-app.netlify.app
```

3. Save — Render redeploys automatically.

---

### Step 5 — Test production

1. Open your **Netlify HTTPS URL** (not localhost).
2. Allow microphone permission when prompted.
3. Hold the mic, speak, release.
4. You should see transcript, AI text, and hear TTS audio.

**If something fails:**

| Symptom | Fix |
|---------|-----|
| CORS error in browser console | `ALLOWED_ORIGINS` must match Netlify URL exactly (including `https://`) |
| “Cannot reach backend” | Check `VITE_API_URL` on Netlify, redeploy frontend after changing it |
| 500 / timeout | Render cold start or Whisper OOM — retry, or upgrade instance RAM |
| Mic blocked | Must use HTTPS (Netlify URL), not `http://` |
| Mixed content blocked | Backend must be `https://` too (Render provides this) |

---

## Environment variables reference

### Backend (`backend/.env` or Render/Railway dashboard)

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | Yes | Free key from [console.groq.com](https://console.groq.com) |
| `ALLOWED_ORIGINS` | Prod: Yes | Comma-separated frontend URLs for CORS |
| `PORT` | Auto | Set by Render/Railway; default `8000` locally |

### Frontend (Netlify → Site settings → Environment variables)

| Variable | Required | Description |
|----------|----------|-------------|
| `VITE_API_URL` | Prod: Yes | Backend URL, e.g. `https://voicedesk-api.onrender.com` |

Rebuild the frontend after changing `VITE_API_URL` (Vite bakes it in at build time).

---

## Deploy everything on one VPS (advanced)

If you prefer one server (DigitalOcean, Linode, Hetzner, AWS EC2):

1. Rent an Ubuntu 22.04 droplet with **at least 2 GB RAM**.
2. Install Docker, clone the repo.
3. Build and run the backend:

```bash
cd backend
docker build -t voicedesk-api .
docker run -d -p 8000:8000 \
  -e GROQ_API_KEY=gsk_xxx \
  -e ALLOWED_ORIGINS=https://yourdomain.com \
  --name voicedesk voicedesk-api
```

4. Build the frontend with your API URL:

```bash
cd frontend
VITE_API_URL=https://api.yourdomain.com npm run build
```

5. Serve `frontend/dist` with **Nginx** or **Caddy** and point DNS at the droplet.
6. Put **HTTPS** in front (Caddy auto-HTTPS is easiest).

---

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | `{"status": "ok"}` |
| `GET` | `/api/health` | Whisper, Groq, ffmpeg status |
| `POST` | `/api/process-voice` | Multipart `audio` → transcript + response + `audio_url` |

---

## Tech stack

| Layer | Technology |
|-------|------------|
| Frontend | React, TypeScript, Vite, MediaRecorder API |
| Backend | FastAPI, uvicorn |
| STT | openai-whisper (`base` model, local CPU) |
| LLM | Groq `llama-3.1-8b-instant` (free tier) |
| TTS | pyttsx3 (SAPI5 on Windows, espeak on Linux) |
| Audio decode | imageio-ffmpeg (bundled ffmpeg) |

---

## Cost summary

| Service | Typical cost |
|---------|----------------|
| Groq API | Free tier with rate limits |
| Netlify (frontend) | Free |
| Render (backend) | Free tier (limited) or ~$7+/mo recommended |
| OpenAI / ElevenLabs | **$0** — not used |

---

## Troubleshooting (local)

| Error | Solution |
|-------|----------|
| `[WinError 2]` on voice upload | Run `pip install imageio-ffmpeg` and restart backend |
| Groq 400 model decommissioned | Uses `llama-3.1-8b-instant` — pull latest code |
| Empty transcript | Speak louder/longer; check mic permissions |
| No TTS audio on Linux server | Dockerfile installs `espeak-ng` — redeploy backend image |

---

## License

MIT — use and modify freely.
