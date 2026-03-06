## 2Care.ai Real-Time Multilingual Voice AI Agent

This project is a minimal reference implementation of the **clinical appointment booking voice AI agent** described in your assignment.
It focuses on:
- **Real-time WebSocket pipeline**
- **Multilingual intent handling (English, Hindi, Tamil)**
- **Session + persistent memory**
- **Appointment tool orchestration (stubs)**
- **Latency measurement and logging**

---

## 1. Project Structure

```text
voice-ai-agent/
  backend/
    main.py                  # FastAPI app + WebSocket voice endpoint
  agent/
    llm_agent.py             # Intent detection + reply generation (rule-based stub)
    tools/
      appointment_tools.py   # Appointment tool stubs (book, cancel, reschedule, availability)
  services/
    speech_to_text.py        # STT integration stub
    text_to_speech.py        # TTS integration stub
    language_detection.py    # Language detection (langdetect)
  memory/
    session_memory.py        # In-memory session context
    persistent_memory.py     # In-memory patient profile store
  requirements.txt
  README.md
```

You can later add:
- `scheduler/appointment_engine.py` for real DB-backed scheduling
- `docs/architecture.png` for the architecture diagram

---

## 2. Setup Instructions

### 2.1. Install dependencies

From the project root:

```bash
pip install -r requirements.txt
```

### 2.2. Run the FastAPI server

From the project root:

```bash
uvicorn backend.main:app --reload
```

The server exposes:
- `GET /health` – basic health check
- `GET /appointments/health` – appointment subsystem health stub
- `GET /campaigns/ping` – outbound campaign stub
- `WS /ws/voice` – real-time voice/text conversation endpoint

---

## 3. Real-Time Conversation Flow

The main pipeline implemented in `backend/main.py`:

```text
Client (audio/text)
  ↓ WebSocket (/ws/voice)
Speech-to-Text (services/speech_to_text.py)      # stubbed
  ↓
Language Detection (services/language_detection.py)
  ↓
Agent Reasoning (agent/llm_agent.py)
  ↓
Tool Orchestration (agent/tools/appointment_tools.py)
  ↓
Text Response
  ↓
Text-to-Speech (services/text_to_speech.py)      # stubbed
  ↓
Client (audio/text)
```

The WebSocket expects JSON messages from the client:

```json
{
  "session_id": "optional-session-id",
  "patient_id": "optional-patient-id",
  "audio_b64": "base64-audio-or-null",
  "text": "optional text to bypass STT in dev"
}
```

The server responds with:

```json
{
  "type": "final",
  "text": "agent natural-language reply",
  "audio_b64": "base64-audio-or-empty",
  "language": "en|hi|ta",
  "session_id": "session-id",
  "latency_ms": {
    "stt": 0.0,
    "agent": 0.0,
    "tts": 0.0,
    "total": 0.0
  }
}
```

For local development, you can **skip real audio** and send only `"text"`; the STT stub is intentionally empty.

---

## 4. Memory Design

- **Session memory** (`SessionMemory` in `memory/session_memory.py`):
  - Stores per-`session_id` state such as:
    - `last_intent`
    - `last_params`
    - `language`
  - Used to keep context across turns within the same conversation.

- **Persistent memory** (`PersistentMemory` in `memory/persistent_memory.py`):
  - Stores per-`patient_id` preferences such as:
    - `preferred_language`
    - (extend with last doctor, preferred hospital, etc.)
  - Used to personalize conversations across sessions.

Both are in-memory implementations; you can swap them to Redis/DB without changing the FastAPI code by keeping the same methods.

---

## 5. Agent and Tools

- **Agent** (`agent/llm_agent.py`):
  - `handle_turn(...)`:
    - Classifies naive intent: `book`, `cancel`, `reschedule`, `check_availability`.
    - Returns an `AgentResult` with `intent` and `params`.
  - `render_reply(...)`:
    - Generates simple multilingual replies (English, Hindi, Tamil) based on intent.
    - In a real system this is where you’d call OpenAI / Llama / Claude.

- **Tools** (`agent/tools/appointment_tools.py`):
  - Stub async functions:
    - `check_availability`
    - `book_appointment`
    - `cancel_appointment`
    - `reschedule_appointment`
  - Currently return fixed demo data; replace with real DB-backed logic later.

---

## 6. Latency Measurement

In `backend/main.py` (`voice_ws` endpoint) the following timings are measured:

- **STT latency** – time to run `speech_to_text`
- **Agent latency** – time to run `agent.handle_turn`
- **TTS latency** – time to run `text_to_speech`
- **Total latency** – from start of message handling to final response

These values are:
- Logged to stdout with a `[latency]` prefix.
- Returned to the client in the `latency_ms` field of the WebSocket response.

You can use these numbers in the README and Loom video to discuss whether you meet the **\< 450ms** target and what trade-offs you made.

---

## 7. How to Extend for the Full Assignment

1. **Replace stubs with real services**:
   - Integrate Whisper / STT API in `speech_to_text.py`.
   - Integrate a TTS engine in `text_to_speech.py`.
   - Use a real LLM in `llm_agent.py` for robust intent + slot extraction.

2. **Add real appointment scheduling**:
   - Create `scheduler/appointment_engine.py` and a proper database (PostgreSQL).
   - Implement validation rules (no double bookings, no past times, valid doctor IDs).

3. **Add outbound campaign scheduler**:
   - Implement a small background job or script that calls your APIs to send reminders and uses the same agent pipeline when a patient responds.

4. **Document architecture + trade-offs**:
   - Add an architecture diagram under `docs/`.
   - Update this README with details about:
     - Memory strategy
     - Latency optimizations
     - Known limitations

