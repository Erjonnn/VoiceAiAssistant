/**
 * voiceApi.ts — HTTP client for the VoiceDesk backend voice pipeline.
 *
 * Sends recorded audio as multipart/form-data and receives transcript,
 * LLM response text, and a URL to the synthesized TTS file.
 */

/**
 * Base URL of the FastAPI server (no trailing slash).
 * Set VITE_API_URL at build time for production (e.g. Netlify env vars).
 */
const API_BASE =
  import.meta.env.VITE_API_URL?.replace(/\/$/, "") ||
  "http://localhost:8000";

/** Successful response shape from POST /api/process-voice */
export interface VoiceProcessResult {
  transcript: string;
  response: string;
  audio_url: string;
}

/** Typed error for failed API calls — includes HTTP status when available. */
export class VoiceApiError extends Error {
  constructor(
    message: string,
    public readonly status?: number
  ) {
    super(message);
    this.name = "VoiceApiError";
  }
}

/**
 * Upload a recorded audio blob and run the full STT → LLM → TTS pipeline.
 *
 * @param audioBlob — WebM blob from useVoiceRecorder (field name: "audio")
 */
export async function processVoice(
  audioBlob: Blob
): Promise<VoiceProcessResult> {
  const formData = new FormData();
  // Backend expects UploadFile named "audio" (matches File(...) in FastAPI).
  formData.append("audio", audioBlob, "recording.webm");

  let response: Response;
  try {
    response = await fetch(`${API_BASE}/api/process-voice`, {
      method: "POST",
      body: formData,
    });
  } catch {
    // Network-level failure (server down, CORS misconfig, offline).
    throw new VoiceApiError(
      "Cannot reach VoiceDesk backend. Is uvicorn running on port 8000?"
    );
  }

  if (!response.ok) {
    let detail = response.statusText;
    try {
      const body = (await response.json()) as { detail?: string };
      if (body.detail) detail = body.detail;
    } catch {
      /* ignore non-JSON error bodies */
    }
    throw new VoiceApiError(detail, response.status);
  }

  return (await response.json()) as VoiceProcessResult;
}

/** Resolve a relative audio_url from the API to a full playable URL. */
export function resolveAudioUrl(audioUrl: string): string {
  if (audioUrl.startsWith("http")) return audioUrl;
  return `${API_BASE}${audioUrl}`;
}
