/**
 * Response.tsx — Displays VoiceDesk's LLM text reply.
 *
 * Uses a distinct background from Transcript and shows a loading indicator
 * while the backend runs STT + Groq + TTS.
 */

interface ResponseProps {
  text: string;
  isLoading: boolean;
}

export default function Response({ text, isLoading }: ResponseProps) {
  const hasText = text.trim().length > 0;

  return (
    <section
      style={{
        background: "rgba(59, 130, 246, 0.12)",
        borderRadius: 12,
        padding: "1rem 1.25rem",
        border: "1px solid rgba(59, 130, 246, 0.35)",
      }}
    >
      <h2
        style={{
          margin: "0 0 0.5rem",
          fontSize: "0.75rem",
          textTransform: "uppercase",
          letterSpacing: "0.08em",
          color: "#60a5fa",
        }}
      >
        VoiceDesk:
      </h2>

      {isLoading ? (
        /* Animated dots while waiting for /api/process-voice */
        <p style={{ margin: 0, color: "#93c5fd" }} aria-live="polite">
          Thinking
          <span className="loading-dots">...</span>
        </p>
      ) : (
        <p style={{ margin: 0, fontSize: "1.05rem", lineHeight: 1.5 }}>
          {hasText ? text : "Your AI response will appear here."}
        </p>
      )}
    </section>
  );
}
