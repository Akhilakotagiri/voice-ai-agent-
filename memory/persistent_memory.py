from typing import Any, Dict


class PersistentMemory:
    """
    Simple in-memory persistent store keyed by patient_id.
    Replace with Redis/DB in a real deployment.
    """

    def __init__(self) -> None:
        self._store: Dict[str, Dict[str, Any]] = {}

    async def get_patient_profile(self, patient_id: str) -> Dict[str, Any]:
        return self._store.get(patient_id, {})

    async def update_patient_profile(self, patient_id: str, data: Dict[str, Any]) -> None:
        current = self._store.get(patient_id, {})
        current.update(data)
        self._store[patient_id] = current

