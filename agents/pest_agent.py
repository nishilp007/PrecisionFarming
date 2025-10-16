# agents/pest_agent.py
import random
import datetime
from typing import Dict, Any
from .base_agent import BaseAgent

class PestAgent(BaseAgent):
    def __init__(self, memory):
        super().__init__("PestAgent", memory)

    async def detect_pests(self, image_bytes: bytes = None) -> Dict[str, Any]:
        # placeholder ML-free detector: random chance
        detected = random.random() < 0.1
        confidence = round(random.uniform(0.5, 0.99), 2) if detected else 0.0
        return {"pest_detected": detected, "confidence": confidence}

    async def run_once(self, image_bytes: bytes = None) -> Dict[str, Any]:
        res = await self.detect_pests(image_bytes)
        text = f"Pest detection: {res}"
        metadata = {"type":"pest", "timestamp": datetime.datetime.utcnow().isoformat(), "detection": res}
        await self.save_memory(text, metadata)
        return res
