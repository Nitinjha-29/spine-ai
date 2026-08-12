"""Cross-platform audio alert helper.

The original prototypes used `winsound`, which only exists on Windows and
would crash on import on Linux/macOS. That's a problem for a GitHub repo
other people (or a Linux deploy server) will run. This module detects the
platform and falls back gracefully, and runs the beep on a background
thread so it never blocks the video loop.
"""
import platform
import sys
import threading

_IS_WINDOWS = platform.system() == "Windows"

if _IS_WINDOWS:
    import winsound


def beep(frequency: int = 2000, duration_ms: int = 100) -> None:
    """Play a short beep without blocking the caller."""
    threading.Thread(target=_beep, args=(frequency, duration_ms), daemon=True).start()


def _beep(frequency: int, duration_ms: int) -> None:
    try:
        if _IS_WINDOWS:
            winsound.Beep(frequency, duration_ms)
        else:
            # Terminal bell fallback for macOS / Linux.
            sys.stdout.write("\a")
            sys.stdout.flush()
    except Exception:
        # A failed beep should never take down the detection loop.
        pass