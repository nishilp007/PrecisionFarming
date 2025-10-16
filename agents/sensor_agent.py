# agents/sensor_agent.py
import random
import datetime
from typing import List, Dict, Any
from .base_agent import BaseAgent

class SensorAgent(BaseAgent):
    """
    Simulated sensor agent. For real sensors replace read_sensor with MQTT/HTTP calls.
    """
    def __init__(self, memory, sensor_ids: List[str] = None):
        super().__init__("SensorAgent", memory)
        self.sensor_ids = sensor_ids or ["soil-moisture-1", "soil-temp-1", "ambient-temp-1"]

    async def read_sensor(self, sensor_id: str):
        # simple simulated readings
        if "moisture" in sensor_id:
            return round(random.uniform(10, 60), 2)
        if "temp" in sensor_id:
            return round(random.uniform(10, 35), 2)
        return None

    async def run_once(self):
        readings = {}
        for s in self.sensor_ids:
            readings[s] = await self.read_sensor(s)
        text = f"Sensor readings: {readings}"
        metadata = {"type":"sensor", "timestamp": datetime.datetime.utcnow().isoformat(), "readings":readings}
        await self.save_memory(text, metadata)
        return readings
