"""
tts.py — Local text-to-speech via pyttsx3 (no paid TTS APIs).

pyttsx3 uses the OS speech engine (SAPI5 on Windows, nsss on macOS, espeak on Linux).
"""

import pyttsx3


def speak(text: str, output_path: str) -> None:
    """
    Synthesize `text` and write audio to `output_path`.

    pyttsx3 limitations:
    - Synchronous only: save_to_file() queues audio; runAndWait() blocks until done.
    - Output is typically WAV even if the path ends in .mp3 (engine-dependent).
    - Not thread-safe — one speak() at a time per process is safest.
    """
    engine = pyttsx3.init()
    # 175 words/min is a natural conversational pace (default is often ~200).
    engine.setProperty("rate", 175)
    engine.setProperty("volume", 1.0)
    engine.save_to_file(text, output_path)
    # Must call runAndWait() or the file may be empty/truncated.
    engine.runAndWait()
    engine.stop()
