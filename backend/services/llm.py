"""
llm.py — Groq cloud LLM for generating concise voice-agent replies (free tier).

Uses the Groq Python SDK with an API key from the environment (.env).
"""

import os

from dotenv import load_dotenv
from groq import Groq

# Load GROQ_API_KEY from backend/.env into os.environ at import time.
load_dotenv()

# System prompt shapes VoiceDesk personality: helpful, brief, suited for spoken replies.
# Short answers reduce TTS latency and feel more natural in a voice conversation.
SYSTEM_PROMPT = (
    "You are VoiceDesk, a helpful AI voice support agent. "
    "Keep responses concise and conversational — under 3 sentences when possible."
)

# llama-3.1-8b-instant: fast, free-tier friendly successor to deprecated llama3-8b-8192.
MODEL_ID = "llama-3.1-8b-instant"

_client: Groq | None = None


def _get_client() -> Groq:
    """Create or reuse a single Groq client instance."""
    global _client
    if _client is None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key or api_key == "your_key_here":
            raise ValueError(
                "GROQ_API_KEY is missing or still set to placeholder. "
                "Add your free key at https://console.groq.com to backend/.env"
            )
        _client = Groq(api_key=api_key)
    return _client


def get_response(transcript: str) -> str:
    """
    Send the user's transcript to Groq and return the assistant's reply text.
    """
    client = _get_client()
    completion = client.chat.completions.create(
        model=MODEL_ID,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": transcript},
        ],
        temperature=0.7,
        max_tokens=256,
    )
    return completion.choices[0].message.content.strip()
