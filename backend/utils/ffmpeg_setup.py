"""
ffmpeg_setup.py — Make ffmpeg available to Whisper on Windows without a manual install.

Whisper decodes WebM/MP3/etc. by shelling out to `ffmpeg`. On Windows, if ffmpeg is
not on PATH you get: [WinError 2] The system cannot find the file specified.

imageio-ffmpeg ships a static ffmpeg binary via pip. We copy it to backend/bin/ffmpeg.exe
so Whisper's subprocess can find a command literally named "ffmpeg".
"""

import os
import shutil
import subprocess
from pathlib import Path

# Local bin folder — ffmpeg.exe is placed here for Whisper to discover on PATH.
BIN_DIR = Path(__file__).resolve().parent.parent / "bin"
FFMPEG_EXE = BIN_DIR / "ffmpeg.exe"

_configured = False


def ensure_ffmpeg() -> str:
    """
    Ensure backend/bin/ffmpeg.exe exists and its directory is on PATH.

    Returns the absolute path to ffmpeg.exe.
    Raises RuntimeError if setup fails.
    """
    global _configured

    # Reuse a system ffmpeg if the user already installed one globally.
    system_ffmpeg = shutil.which("ffmpeg")
    if system_ffmpeg:
        return system_ffmpeg

    BIN_DIR.mkdir(parents=True, exist_ok=True)

    if not FFMPEG_EXE.is_file():
        try:
            import imageio_ffmpeg
        except ImportError as exc:
            raise RuntimeError(
                "ffmpeg is not installed and imageio-ffmpeg is missing. "
                "Run: pip install imageio-ffmpeg"
            ) from exc

        bundled = Path(imageio_ffmpeg.get_ffmpeg_exe())
        if not bundled.is_file():
            raise RuntimeError(f"Bundled ffmpeg not found at {bundled}")

        # imageio names the binary ffmpeg-win64-vX.exe — Whisper expects "ffmpeg".
        shutil.copy2(bundled, FFMPEG_EXE)

    if not _configured:
        os.environ["PATH"] = str(BIN_DIR) + os.pathsep + os.environ.get("PATH", "")
        _configured = True

    return str(FFMPEG_EXE)


def ffmpeg_status() -> str:
    """Return 'available' or 'missing' for health checks."""
    try:
        ensure_ffmpeg()
        return "available"
    except Exception:
        return "missing"


def verify_ffmpeg() -> None:
    """Smoke-test ffmpeg; raises with a helpful message if it cannot run."""
    exe = ensure_ffmpeg()
    try:
        subprocess.run(
            [exe, "-version"],
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        raise RuntimeError(
            "ffmpeg could not be executed. Reinstall dependencies: "
            "pip install imageio-ffmpeg"
        ) from exc
