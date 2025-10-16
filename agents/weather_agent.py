# agents/weather_agent.py
import random
import datetime
from .base_agent import BaseAgent
from typing import Dict, Any

class WeatherAgent(BaseAgent):
    def __init__(self, memory):
        super().__init__("WeatherAgent", memory)

    async def get_forecast(self) -> Dict[str, Any]:
        # Simulated forecast: swap to a real API call if needed (async HTTP)
        return {
            "temp_C": round(random.uniform(15, 32), 1),
            "rain_prob": round(random.uniform(0, 80), 1),
            "wind_kmph": round(random.uniform(0, 30), 1)
        }

    async def run_once(self):
        f = await self.get_forecast()
        text = f"Weather forecast: {f}"
        metadata = {"type":"weather", "timestamp": datetime.datetime.utcnow().isoformat(), "forecast": f}
        await self.save_memory(text, metadata)
        return f
