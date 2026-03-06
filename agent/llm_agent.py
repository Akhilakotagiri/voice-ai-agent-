from dataclasses import dataclass
from typing import Any, Dict


@dataclass
class AgentResult:
    intent: str
    params: Dict[str, Any]


class LlmAgent:
    """
    Very simple rule-based agent to keep the assignment runnable without LLM keys.
    You can replace the logic in `handle_turn` and `render_reply` with real LLM calls.
    """

    async def handle_turn(
        self,
        user_text: str,
        language: str,
        session_state: Dict[str, Any],
        patient_profile: Dict[str, Any],
    ) -> AgentResult:
        text_lower = user_text.lower()

        # Naive intent classification
        if "cancel" in text_lower or "रद्द" in text_lower or "cancel" in user_text:
            intent = "cancel"
        elif "reschedule" in text_lower or "change" in text_lower:
            intent = "reschedule"
        elif "available" in text_lower or "slot" in text_lower:
            intent = "check_availability"
        else:
            intent = "book"

        # For this demo we keep params empty; real impl. would extract doctor/date/time.
        params: Dict[str, Any] = {}

        return AgentResult(intent=intent, params=params)

    async def render_reply(
        self,
        intent: str,
        params: Dict[str, Any],
        tool_result: Dict[str, Any],
        language: str,
    ) -> str:
        # Simple multilingual templates based on intent
        if language == "hi":
            if intent == "book":
                return "आपकी अपॉइंटमेंट बुक करने के लिए विवरण चाहिए, कृपया डॉक्टर और समय बताइए।"
            if intent == "cancel":
                return "मैं आपकी अपॉइंटमेंट रद्द कर सकता हूँ, कृपया अपॉइंटमेंट आईडी बताइए।"
            if intent == "reschedule":
                return "मैं आपकी अपॉइंटमेंट का समय बदल सकता हूँ, नया समय बताइए।"
            if intent == "check_availability":
                return "मैं डॉक्टर की उपलब्धता देख रहा हूँ।"
            return "मैं आपकी अपॉइंटमेंट में मदद कर सकता हूँ, कृपया और जानकारी दीजिए।"

        if language == "ta":
            if intent == "book":
                return "உங்கள் நேரத்தை பதிவு செய்ய மருத்துவர் பெயரும் நேரமும் சொல்லுங்கள்."
            if intent == "cancel":
                return "உங்கள் அப்பாயின்மெண்ட் ரத்து செய்ய ஐடி கொடுக்கவும்."
            if intent == "reschedule":
                return "நேரத்தை மாற்ற புதிய நேரத்தை சொல்லுங்கள்."
            if intent == "check_availability":
                return "மருத்துவர் காலி நேரங்களை பார்க்கிறேன்."
            return "நான் உங்களுக்கு அப்பாயின்மெண்ட் பற்றி உதவ முடியும், மேலும் விவரம் சொல்லுங்கள்."

        # Default: English
        if intent == "book":
            return "To book your appointment I need the doctor and preferred time."
        if intent == "cancel":
            return "I can cancel your appointment, please provide the appointment ID."
        if intent == "reschedule":
            return "I can reschedule your appointment, please tell me the new time."
        if intent == "check_availability":
            return "I am checking the doctor's availability for you."
        return "I can help with booking, rescheduling, or cancelling your appointment. Please provide more details."

