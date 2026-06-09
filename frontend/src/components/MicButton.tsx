/**
 * MicButton.tsx — Hold-to-talk circular microphone control.
 *
 * Uses mousedown/mouseup (and touch equivalents) instead of click so the user
 * can press-and-hold naturally like a walkie-talkie — click would require
 * separate start/stop taps.
 */

interface MicButtonProps {
  isRecording: boolean;
  isProcessing: boolean;
  onStart: () => void;
  onStop: () => void;
  disabled?: boolean;
}

export default function MicButton({
  isRecording,
  isProcessing,
  onStart,
  onStop,
  disabled = false,
}: MicButtonProps) {
  const isDisabled = disabled || isProcessing;

  const handlePointerDown = () => {
    if (!isDisabled && !isRecording) onStart();
  };

  const handlePointerUp = () => {
    if (isRecording) onStop();
  };

  // Background: red while recording, gray when idle, dimmed when processing.
  const background = isProcessing
    ? "#64748b"
    : isRecording
      ? "#ef4444"
      : "#475569";

  return (
    <button
      type="button"
      aria-label={isRecording ? "Recording — release to send" : "Hold to speak"}
      disabled={isDisabled}
      onMouseDown={handlePointerDown}
      onMouseUp={handlePointerUp}
      onMouseLeave={isRecording ? handlePointerUp : undefined}
      onTouchStart={(e) => {
        e.preventDefault();
        handlePointerDown();
      }}
      onTouchEnd={(e) => {
        e.preventDefault();
        handlePointerUp();
      }}
      style={{
        width: 80,
        height: 80,
        borderRadius: "50%",
        border: "none",
        background,
        color: "#fff",
        cursor: isDisabled ? "not-allowed" : "pointer",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        boxShadow: isRecording
          ? "0 0 0 4px rgba(239, 68, 68, 0.35)"
          : "0 4px 14px rgba(0,0,0,0.25)",
        transition: "background 0.2s, box-shadow 0.2s",
        opacity: isDisabled ? 0.6 : 1,
      }}
    >
      {/* Simple inline SVG microphone icon */}
      <svg
        width="32"
        height="32"
        viewBox="0 0 24 24"
        fill="currentColor"
        aria-hidden
      >
        <path d="M12 14a3 3 0 0 0 3-3V5a3 3 0 0 0-6 0v6a3 3 0 0 0 3 3zm5-3a5 5 0 0 1-10 0H5a7 7 0 0 0 6 6.71V21h2v-3.29A7 7 0 0 0 19 11h-2z" />
      </svg>
    </button>
  );
}
