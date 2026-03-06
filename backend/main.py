import json
import time
import uuid
from typing import Any, Dict, Optional

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from memory.session_memory import SessionMemory
from memory.persistent_memory import PersistentMemory
from services.language_detection import detect_language
from services.speech_to_text import speech_to_text
from services.text_to_speech import text_to_speech
from agent.llm_agent import LlmAgent
from agent.tools.appointment_tools import (
    check_availability,
    book_appointment,
    cancel_appointment,
    reschedule_appointment,
)


app = FastAPI(title="2Care.ai Voice AI Agent", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

session_memory = SessionMemory()
persistent_memory = PersistentMemory()
agent = LlmAgent()


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "running"}


@app.websocket("/ws/voice")
async def voice_ws(websocket: WebSocket) -> None:
    """
    WebSocket endpoint for real-time voice conversation.

    To keep this assignment implementation simple and self-contained,
    the client sends JSON messages with optional base64-encoded audio.

    Message format (from client):
    {
      "session_id": "optional-session-id",
      "patient_id": "optional-patient-id",
      "audio_b64": "base64-audio-bytes" | null,
      "text": "if you want to bypass STT"
    }

    Message format (from server):
    {
      "type": "partial" | "final",
      "text": "agent text response",
      "audio_b64": "optional-base64-audio",
      "latency_ms": {
          "stt": <float>,
          "agent": <float>,
          "tts": <float>,
          "total": <float>
      }
    }
    """
    await websocket.accept()

    session_id: Optional[str] = None
    try:
        while True:
            raw = await websocket.receive_text()
            try:
                payload = json.loads(raw)
            except json.JSONDecodeError:
                await websocket.send_text(json.dumps({"error": "Invalid JSON"}))
                continue

            session_id = payload.get("session_id") or str(uuid.uuid4())
            patient_id = payload.get("patient_id")
            audio_b64 = payload.get("audio_b64")
            provided_text = payload.get("text")

            t0 = time.perf_counter()

            # Speech-to-Text
            if provided_text:
                user_text = provided_text
                stt_latency = 0.0
            else:
                stt_start = time.perf_counter()
                user_text = await speech_to_text(audio_b64)
                stt_latency = (time.perf_counter() - stt_start) * 1000

            if not user_text:
                await websocket.send_text(json.dumps({"error": "Empty input"}))
                continue

            # Language detection
            lang = detect_language(user_text)

            # Session and persistent memory lookup
            session_ctx = await session_memory.get_session(session_id)
            patient_prefs = (
                await persistent_memory.get_patient_profile(patient_id)
                if patient_id
                else {}
            )

            # Agent reasoning
            agent_start = time.perf_counter()
            agent_result = await agent.handle_turn(
                user_text=user_text,
                language=lang,
                session_state=session_ctx,
                patient_profile=patient_prefs,
            )
            agent_latency = (time.perf_counter() - agent_start) * 1000

            # Tool orchestration (appointment APIs)
            tool_output: Dict[str, Any] = {}
            if agent_result.intent == "check_availability":
                tool_output = await check_availability(agent_result.params)
            elif agent_result.intent == "book":
                tool_output = await book_appointment(agent_result.params)
            elif agent_result.intent == "cancel":
                tool_output = await cancel_appointment(agent_result.params)
            elif agent_result.intent == "reschedule":
                tool_output = await reschedule_appointment(agent_result.params)

            # Let agent produce final natural-language reply based on tool result
            reply_text = await agent.render_reply(
                intent=agent_result.intent,
                params=agent_result.params,
                tool_result=tool_output,
                language=lang,
            )

            # Update memories
            await session_memory.update_session(
                session_id,
                {
                    "last_intent": agent_result.intent,
                    "last_params": agent_result.params,
                    "language": lang,
                },
            )
            if patient_id and lang:
                await persistent_memory.update_patient_profile(
                    patient_id, {"preferred_language": lang}
                )

            # Text-to-Speech
            tts_start = time.perf_counter()
            reply_audio_b64 = await text_to_speech(reply_text, language=lang)
            tts_latency = (time.perf_counter() - tts_start) * 1000

            total_latency = (time.perf_counter() - t0) * 1000

            # Log latency (for now just print; in real system push to logging/metrics)
            print(
                f"[latency] session={session_id} "
                f"stt={stt_latency:.1f}ms agent={agent_latency:.1f}ms "
                f"tts={tts_latency:.1f}ms total={total_latency:.1f}ms"
            )

            response_payload = {
                "type": "final",
                "text": reply_text,
                "audio_b64": reply_audio_b64,
                "latency_ms": {
                    "stt": round(stt_latency, 1),
                    "agent": round(agent_latency, 1),
                    "tts": round(tts_latency, 1),
                    "total": round(total_latency, 1),
                },
                "language": lang,
                "session_id": session_id,
            }

            await websocket.send_text(json.dumps(response_payload))

    except WebSocketDisconnect:
        return


@app.get("/appointments/health")
def appointments_health() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/campaigns/ping")
def campaigns_ping() -> Dict[str, str]:
    """
    Simple placeholder endpoint for outbound campaign scheduler.
    Real telephony integration would live in a separate worker.
    """
    return {"status": "campaign-engine-ready"}

