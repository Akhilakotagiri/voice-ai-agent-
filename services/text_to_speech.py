import base64


async def text_to_speech(text: str, language: str) -> str:
    """
    Stub implementation of TTS.

    In a real system this would call a TTS engine (e.g. Azure, Google, AWS, or
    OpenAI), returning base64-encoded audio.

    For now, we just return an empty dummy payload so the pipeline works end-to-end.
    """
    _ = (text, language)
    dummy_audio = b""
    return base64.b64encode(dummy_audio).decode("ascii")

