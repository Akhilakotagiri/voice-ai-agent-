"""
Test script for the 2Care.ai Voice AI Agent WebSocket pipeline.

Run this AFTER starting the server:
    uvicorn backend.main:app --reload

Usage:
    python test_voice_agent.py
"""

import asyncio
import json
import sys

try:
    import websockets
except ImportError:
    print("Install websockets: pip install websockets")
    sys.exit(1)


async def test_voice_agent():
    uri = "ws://127.0.0.1:8000/ws/voice"

    print("=" * 60)
    print("2Care.ai Voice AI Agent — WebSocket Test")
    print("=" * 60)
    print(f"Connecting to {uri}...")
    print()

    async with websockets.connect(uri) as ws:
        # Test 1: English - Book intent
        print("[Test 1] Sending: 'I want to book an appointment'")
        await ws.send(json.dumps({"text": "I want to book an appointment"}))
        resp = json.loads(await ws.recv())
        print(f"  Reply: {resp['text']}")
        print(f"  Language: {resp.get('language', 'N/A')}")
        print(f"  Latency: {resp.get('latency_ms', {})}")
        print()

        # Test 2: English - Cancel intent
        print("[Test 2] Sending: 'I need to cancel my appointment'")
        await ws.send(json.dumps({"text": "I need to cancel my appointment"}))
        resp = json.loads(await ws.recv())
        print(f"  Reply: {resp['text']}")
        print(f"  Latency: {resp.get('latency_ms', {})}")
        print()

        # Test 3: English - Check availability
        print("[Test 3] Sending: 'Are there any slots available?'")
        await ws.send(json.dumps({"text": "Are there any slots available?"}))
        resp = json.loads(await ws.recv())
        print(f"  Reply: {resp['text']}")
        print(f"  Latency: {resp.get('latency_ms', {})}")
        print()

        # Test 4: Hindi - Book intent
        print("[Test 4] Sending: 'मुझे अपॉइंटमेंट बुक करनी है' (Hindi: I want to book appointment)")
        await ws.send(json.dumps({"text": "मुझे अपॉइंटमेंट बुक करनी है"}))
        resp = json.loads(await ws.recv())
        print(f"  Reply: {resp['text']}")
        print(f"  Language: {resp.get('language', 'N/A')}")
        print(f"  Latency: {resp.get('latency_ms', {})}")
        print()

        # Test 5: Session persistence (same session_id)
        print("[Test 5] Sending with session_id for context persistence")
        await ws.send(json.dumps({
            "text": "I want to reschedule",
            "session_id": "test-session-123",
            "patient_id": "patient-456"
        }))
        resp = json.loads(await ws.recv())
        print(f"  Reply: {resp['text']}")
        print(f"  Session ID: {resp.get('session_id', 'N/A')}")
        print()

    print("=" * 60)
    print("All tests completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    try:
        asyncio.run(test_voice_agent())
    except ConnectionRefusedError:
        print("ERROR: Could not connect. Is the server running?")
        print("Start it with: uvicorn backend.main:app --reload")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)
