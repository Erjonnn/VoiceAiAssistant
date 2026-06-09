/**
 * Vite configuration for the VoiceDesk React frontend.
 *
 * The dev server runs on port 5173 (default) and talks to FastAPI on :8000.
 * Backend CORS already allows http://localhost:5173 — no proxy required.
 */
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    host: true,
  },
});
