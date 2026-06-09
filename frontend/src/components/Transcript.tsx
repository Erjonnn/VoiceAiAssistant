/**
 * Transcript.tsx — Displays the user's speech after Whisper STT.
 *
 * Conditional rendering: empty state before first recording vs. actual text.
 */

interface TranscriptProps {
  text: string;
}

export default function Transcript({ text }: TranscriptProps) {
  const hasText = text.trim().length > 0;

  return (
    <section
      style={{
        background: "rgba(30, 41, 59, 0.8)",
        borderRadius: 12,
        padding: "1rem 1.25rem",
        border: "1px solid #334155",
      }}
    >
      <h2
        style={{
          margin: "0 0 0.5rem",
          fontSize: "0.75rem",
          textTransform: "uppercase",
          letterSpacing: "0.08em",
          color: "#94a3b8",
        }}
      >
        You said:
      </h2>
      {/* Show placeholder until we have a transcript from the backend */}
      <p style={{ margin: 0, fontSize: "1.05rem", lineHeight: 1.5 }}>
        {hasText ? text : "Start speaking..."}
      </p>
    </section>
  );
}
