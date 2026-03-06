from typing import Any, Dict


class SessionMemory:
    """
    Simple in-memory session store.
    For production, back this with Redis using the same interface.
    """

    def __init__(self) -> None:
        self._store: Dict[str, Dict[str, Any]] = {}

    async def get_session(self, session_id: str) -> Dict[str, Any]:
        return self._store.get(session_id, {})

    async def update_session(self, session_id: str, data: Dict[str, Any]) -> None:
        current = self._store.get(session_id, {})
        current.update(data)
        self._store[session_id] = current

