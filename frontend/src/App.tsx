/**
 * App.tsx — Root VoiceDesk UI: mic control, status, transcript, response, playback.
 *
 * Flow:
 * 1. User holds mic → MediaRecorder captures WebM
 * 2. On release → blob POSTed to /api/process-voice
 * 3. UI updates with transcript + LLM text; AudioPlayer plays TTS
 */

import { useEffect, useState } from "react";
import MicButton from "./components/MicButton";
import Transcript from "./components/Transcript";
import Response from "./components/Response";
import AudioPlayer from "./components/AudioPlayer";
import { useVoiceRecorder } from "./hooks/useVoiceRecorder";
import { processVoice, VoiceApiError } from "./api/voiceApi";

type Status = "idle" | "recording" | "processing" | "error";

export default function App() {
  const { isRecording, audioBlob, startRecording, stopRecording, error: micError } =
    useVoiceRecorder();

  const [status, setStatus] = useState<Status>("idle");
  const [transcript, setTranscript] = useState("");
  const [response, setResponse] = useState("");
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const [apiError, setApiError] = useState<string | null>(null);

  // When recording starts/stops, reflect status in the header indicator.
  useEffect(() => {
    if (isRecording) setStatus("recording");
    else if (status === "recording") setStatus("idle");
  }, [isRecording, status]);

  // After user releases mic, audioBlob is set — send it to the backend.
  useEffect(() => {
    if (!audioBlob) return;

    let cancelled = false;

    (async () => {
      setStatus("processing");
      setApiError(null);
      setAudioUrl(null);

      try {
        const result = await processVoice(audioBlob);
        if (cancelled) return;

        setTranscript(result.transcript);
        setResponse(result.response);
        setAudioUrl(result.audio_url);
        setStatus("idle");
      } catch (err) {
        if (cancelled) return;
        const message =
          err instanceof VoiceApiError
            ? err.message
            : "Something went wrong processing your voice.";
        setApiError(message);
        setStatus("error");
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [audioBlob]);

  const statusLabel: Record<Status, string> = {
    idle: "Ready — hold mic to speak",
    recording: "Listening...",
    processing: "Processing your message...",
    error: "Error",
  };

  const statusColor: Record<Status, string> = {
    idle: "#22c55e",
    recording: "#ef4444",
    processing: "#f59e0b",
    error: "#ef4444",
  };

  return (
    <div
      style={{
        maxWidth: 520,
        margin: "0 auto",
        padding: "2rem 1.5rem",
        minHeight: "100vh",
        display: "flex",
        flexDirection: "column",
        gap: "1.25rem",
      }}
    >
      <header style={{ textAlign: "center" }}>
        <h1 style={{ margin: "0 0 0.25rem", fontSize: "1.75rem" }}>VoiceDesk</h1>
        <p style={{ margin: 0, color: "#94a3b8", fontSize: "0.95rem" }}>
          AI Voice Support Agent
        </p>
      </header>

      {/* Status pill — color reflects current pipeline stage */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          gap: "0.5rem",
          fontSize: "0.9rem",
          color: "#cbd5e1",
        }}
      >
        <span
          style={{
            width: 10,
            height: 10,
            borderRadius: "50%",
            background: statusColor[status],
            boxShadow: `0 0 8px ${statusColor[status]}`,
          }}
          aria-hidden
        />
        {statusLabel[status]}
      </div>

      <div style={{ display: "flex", justifyContent: "center", padding: "0.5rem 0" }}>
        <MicButton
          isRecording={isRecording}
          isProcessing={status === "processing"}
          onStart={startRecording}
          onStop={stopRecording}
        />
      </div>

      {(micError || apiError) && (
        <p
          role="alert"
          style={{
            margin: 0,
            padding: "0.75rem 1rem",
            background: "rgba(239, 68, 68, 0.15)",
            border: "1px solid #ef4444",
            borderRadius: 8,
            color: "#fca5a5",
            fontSize: "0.9rem",
          }}
        >
          {micError || apiError}
        </p>
      )}

      <Transcript text={transcript} />
      <Response text={response} isLoading={status === "processing"} />
      <AudioPlayer audioUrl={audioUrl} />
    </div>
  );
}
