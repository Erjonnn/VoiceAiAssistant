/**
 * main.tsx — React application bootstrap.
 *
 * Mounts the root <App /> into the #root div from index.html.
 */
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import "./index.css";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>
);
