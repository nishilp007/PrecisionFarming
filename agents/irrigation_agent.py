# agents/irrigation_agent.py
import datetime
from typing import Dict, Any
from .base_agent import BaseAgent

class IrrigationAgent(BaseAgent):
    def __init__(self, memory, moisture_threshold: float = 25.0):
        super().__init__("IrrigationAgent", memory)
        self.moisture_threshold = moisture_threshold

    async def decide(self, sensor_readings: Dict[str, Any], crop_health: Dict[str, Any], weather: Dict[str, Any]) -> Dict[str, Any]:
        soil_keys = [k for k in sensor_readings.keys() if "moisture" in k]
        moisture_vals = [sensor_readings[k] for k in soil_keys] or [50]
        avg_moisture = sum(moisture_vals) / len(moisture_vals)
        should_water = False
        reasons = []
        if avg_moisture < self.moisture_threshold:
            should_water = True
            reasons.append(f"avg_moisture {avg_moisture:.1f} < {self.moisture_threshold}")
        if weather.get("rain_prob", 0) > 60:
            should_water = False
            reasons.append("high rain probability")
        if crop_health.get("health_score", 1.0) < 0.3:
            reasons.append("crop health low")
        res = {"should_water": should_water, "avg_moisture": avg_moisture, "reasons": reasons}
        text = f"Irrigation decision: {res}"
        metadata = {"type":"irrigation_decision", "timestamp": datetime.datetime.utcnow().isoformat(), "decision": res}
        await self.save_memory(text, metadata)
        return res
