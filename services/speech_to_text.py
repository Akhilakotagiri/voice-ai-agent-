import base64
from typing import Optional


async def speech_to_text(audio_b64: Optional[str]) -> str:
    """
    Stub implementation of STT.

    For the assignment demo, you can send plain text from the client instead
    (see websocket handler in backend/main.py). This function exists to show
    where a real STT API (Whisper, etc.) would be integrated.
    """
    if not audio_b64:
        return ""

    try:
        # In a real implementation you would decode and send to an STT engine.
        base64.b64decode(audio_b64)
    except Exception:
        return ""

    # Placeholder: pretend STT always returns an empty string
    # to force use of the "text" shortcut during local testing.
    return ""

