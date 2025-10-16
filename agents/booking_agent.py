# agents/booking_agent.py
import datetime
from typing import Any, Dict
from .base_agent import BaseAgent
from booking_db import create_booking, list_bookings

class BookingAgent(BaseAgent):
    def __init__(self, memory):
        super().__init__("BookingAgent", memory)

    async def create_booking(self, user_name: str, service_type: str, scheduled_at: datetime.datetime, notes: str = None) -> int:
        booking_id = await create_booking(user_name, service_type, scheduled_at, notes)
        text = f"Booking created id={booking_id} user={user_name} service={service_type} at={scheduled_at}"
        metadata = {"type":"booking", "timestamp": datetime.datetime.utcnow().isoformat(), "booking_id": booking_id}
        await self.save_memory(text, metadata)
        return booking_id

    async def list_bookings(self):
        return await list_bookings()
