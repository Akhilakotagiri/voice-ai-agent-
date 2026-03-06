# 2Care.ai Voice AI Agent — Complete Assessment Guide

## Is It Done? ✅

**Yes.** The core assessment is complete. You have a working **clinical appointment booking voice AI agent** with:

- ✅ Real-time WebSocket pipeline
- ✅ Multilingual support (English, Hindi, Tamil)
- ✅ Session + persistent memory
- ✅ Appointment tools (book, cancel, reschedule, availability)
- ✅ Latency measurement and logging
- ✅ REST health endpoints (visible at `127.0.0.1:8000/docs`)

---

## Step-by-Step: From Basic to End

### Step 1: Project Setup (Basics)

**What happens:** You install dependencies and start the server.

```bash
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

**Files involved:**
- `requirements.txt` — FastAPI, uvicorn, langdetect, etc.
- `backend/main.py` — FastAPI app entry point

**Result:** Server runs at `http://127.0.0.1:8000`. The `/docs` page (Swagger UI) shows the API.

---

### Step 2: REST Health Endpoints (What You See in the Screenshot)

**What happens:** Three simple GET endpoints verify the system is running.

| Endpoint | Purpose |
|----------|---------|
| `GET /health` | Overall app health |
| `GET /appointments/health` | Appointment subsystem status |
| `GET /campaigns/ping` | Outbound campaign engine readiness |

**Code location:** `backend/main.py` lines 38–203

**How to test:** Open `http://127.0.0.1:8000/health` in a browser or use the "Try it out" buttons in `/docs`.

---

### Step 3: WebSocket Connection — The Main Voice Pipeline

**What happens:** A client connects to `WS /ws/voice` and sends JSON messages.

**Client sends:**
```json
{
  "session_id": "optional-session-id",
  "patient_id": "optional-patient-id",
  "audio_b64": "base64-audio-or-null",
  "text": "I want to book an appointment"
}
```

- **text** — Used for dev/testing (bypasses real audio/STT)
- **audio_b64** — For real voice (STT stub is in place but returns empty)
- **session_id** — Tracks conversation
- **patient_id** — Tracks patient preferences across sessions

---

### Step 4: Speech-to-Text (STT)

**What happens:** If the client sends `text`, it is used directly. If it sends `audio_b64`, STT would convert it to text.

**File:** `services/speech_to_text.py`

**Current state:** Stub — returns empty string for audio. For demos, use `text` in the JSON.

---

### Step 5: Language Detection

**What happens:** The user’s text is analyzed to detect language (English, Hindi, Tamil).

**File:** `services/language_detection.py`

**Logic:** Uses `langdetect` and maps to `"en"`, `"hi"`, or `"ta"`.

---

### Step 6: Memory Lookup

**What happens:** The system loads context for the current session and patient.

| Memory Type | File | Purpose |
|-------------|------|---------|
| **Session** | `memory/session_memory.py` | Per-session: last intent, params, language |
| **Persistent** | `memory/persistent_memory.py` | Per-patient: preferred language, etc. |

Both are in-memory; they can be swapped for Redis/DB later.

---

### Step 7: Agent Reasoning (Intent Detection)

**What happens:** The agent classifies the user’s intent.

**File:** `agent/llm_agent.py`

**Intents:**
- `book` — Book appointment
- `cancel` — Cancel appointment
- `reschedule` — Reschedule appointment
- `check_availability` — Check doctor availability

**Logic:** Simple keyword matching (e.g. "cancel", "रद्द", "slot", "available"). In production this would be an LLM.

---

### Step 8: Tool Orchestration

**What happens:** Based on intent, the correct appointment tool is called.

**File:** `agent/tools/appointment_tools.py`

| Intent | Tool | Returns |
|--------|------|---------|
| `check_availability` | `check_availability()` | Demo slots: 10:30, 14:00, 16:30 |
| `book` | `book_appointment()` | Demo appointment ID |
| `cancel` | `cancel_appointment()` | Status: cancelled |
| `reschedule` | `reschedule_appointment()` | Status: rescheduled |

These are stubs; real logic would use a database.

---

### Step 9: Reply Generation

**What happens:** The agent turns intent + tool result into a natural-language reply in the detected language.

**File:** `agent/llm_agent.py` — `render_reply()`

**Example (English, book intent):**  
"To book your appointment I need the doctor and preferred time."

**Example (Hindi, cancel intent):**  
"मैं आपकी अपॉइंटमेंट रद्द कर सकता हूँ, कृपया अपॉइंटमेंट आईडी बताइए।"

---

### Step 10: Memory Update

**What happens:** Session and patient memories are updated.

- **Session:** last_intent, last_params, language
- **Persistent:** preferred_language (if patient_id provided)

---

### Step 11: Text-to-Speech (TTS)

**What happens:** Reply text would be converted to audio.

**File:** `services/text_to_speech.py`

**Current state:** Stub — returns empty base64. Pipeline is ready for a real TTS API.

---

### Step 12: Latency Measurement

**What happens:** Each step is timed and reported.

**Measured:**
- `stt` — Speech-to-text
- `agent` — Agent reasoning
- `tts` — Text-to-speech
- `total` — End-to-end

**Output:** Logged to console and included in the WebSocket response.

---

### Step 13: Response to Client

**What happens:** The server sends a JSON response back over the WebSocket.

```json
{
  "type": "final",
  "text": "To book your appointment I need the doctor and preferred time.",
  "audio_b64": "",
  "language": "en",
  "session_id": "abc-123",
  "latency_ms": {
    "stt": 0.0,
    "agent": 2.1,
    "tts": 0.0,
    "total": 3.5
  }
}
```

---

## End-to-End Flow Diagram

```
Client sends JSON (text or audio_b64)
         │
         ▼
┌─────────────────────┐
│  Speech-to-Text     │  (stub: use "text" for dev)
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│  Language Detection │  → en / hi / ta
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│  Memory Lookup      │  → session + patient profile
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│  Agent (Intent)     │  → book / cancel / reschedule / check_availability
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│  Tool Orchestration │  → appointment_tools.py
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│  Render Reply       │  → multilingual natural language
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│  Update Memories    │
└─────────┬───────────┘
          ▼
┌─────────────────────┐
│  Text-to-Speech     │  (stub: empty audio)
└─────────┬───────────┘
          ▼
Client receives JSON (text, audio_b64, latency_ms)
```

---

## How to Run and Test

1. **Start the server:**
   ```bash
   uvicorn backend.main:app --reload
   ```

2. **Open API docs:**  
   http://127.0.0.1:8000/docs

3. **Test health endpoints:**  
   Use "Try it out" for `/health`, `/appointments/health`, `/campaigns/ping`.

4. **Test the voice pipeline:**  
   Run the provided `test_voice_agent.py` script (see below).
