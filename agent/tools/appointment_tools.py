from typing import Any, Dict


async def check_availability(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Stub for checking doctor's availability.
    In a real implementation this would query the appointment database.
    """
    _ = params
    return {"available_slots": ["10:30", "14:00", "16:30"]}


async def book_appointment(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Stub for booking an appointment.
    """
    _ = params
    return {"status": "booked", "appointment_id": "demo-123"}


async def cancel_appointment(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Stub for cancelling an appointment.
    """
    _ = params
    return {"status": "cancelled"}


async def reschedule_appointment(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Stub for rescheduling an appointment.
    """
    _ = params
    return {"status": "rescheduled", "appointment_id": "demo-123"}

