/**
 * AudioPlayer.tsx — Plays synthesized TTS audio from the backend /static route.
 *
 * Uses the native HTML <audio> element with autoPlay so the voice loop
 * completes without an extra click after the API returns.
 */

import { useEffect, useRef } from "react";
import { resolveAudioUrl } from "../api/voiceApi";

interface AudioPlayerProps {
  /** Relative or absolute URL returned by POST /api/process-voice */
  audioUrl: string | null;
}

export default function AudioPlayer({ audioUrl }: AudioPlayerProps) {
  const audioRef = useRef<HTMLAudioElement>(null);

  useEffect(() => {
    if (!audioUrl || !audioRef.current) return;

    const fullUrl = resolveAudioUrl(audioUrl);
    // Cache-bust so repeated responses reload fresh TTS output.
    audioRef.current.src = `${fullUrl}?t=${Date.now()}`;
    audioRef.current.load();
    audioRef.current.play().catch(() => {
      // Autoplay may be blocked until user interacts — mic hold counts as gesture.
    });
  }, [audioUrl]);

  if (!audioUrl) return null;

  return (
    <div
      style={{
        marginTop: "0.5rem",
        padding: "0.75rem 1rem",
        background: "rgba(15, 23, 42, 0.6)",
        borderRadius: 8,
        border: "1px solid #334155",
      }}
    >
      <p
        style={{
          margin: "0 0 0.5rem",
          fontSize: "0.75rem",
          color: "#94a3b8",
        }}
      >
        🔊 Playing response
      </p>
      <audio ref={audioRef} controls style={{ width: "100%" }}>
        Your browser does not support the audio element.
      </audio>
    </div>
  );
}
