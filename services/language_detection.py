from langdetect import detect


def detect_language(text: str) -> str:
    """
    Very simple language detection wrapper.
    Returns ISO-like codes: "en", "hi", "ta" (default "en" on error/unknown).
    """
    try:
        code = detect(text)
    except Exception:
        return "en"

    # Map langdetect codes to our three supported languages
    if code.startswith("hi"):
        return "hi"
    if code.startswith("ta"):
        return "ta"
    return "en"

