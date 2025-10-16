# agents/crop_health_agent.py
import numpy as np
import io
import datetime
from typing import Dict, Any
from PIL import Image
import cv2
import random
from .base_agent import BaseAgent

class CropHealthAgent(BaseAgent):
    def __init__(self, memory):
        super().__init__("CropHealthAgent", memory)

    async def analyze_image(self, image_bytes: bytes) -> Dict[str, Any]:
        """
        Proxy NDVI-like analysis using RGB -> HSV green masking.
        """
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        arr = np.array(img)
        hsv = cv2.cvtColor(arr, cv2.COLOR_RGB2HSV)
        lower = np.array([35, 40, 40])
        upper = np.array([85, 255, 255])
        mask = cv2.inRange(hsv, lower, upper)
        green_ratio = mask.sum() / (mask.size)
        health_score = float(min(1.0, green_ratio * 2.0))
        return {"green_ratio": green_ratio, "health_score": health_score}

    async def run_once(self, image_bytes: bytes = None) -> Dict[str, Any]:
        if image_bytes is None:
            # generate a synthetic green image
            h,w = 256,256
            base = np.zeros((h,w,3), dtype=np.uint8)
            green_val = random.randint(50,200)
            base[:,:,1] = green_val
            for _ in range(10):
                x,y = random.randint(0,w-10), random.randint(0,h-10)
                base[y:y+10, x:x+10] = [random.randint(0,40), random.randint(0,255), random.randint(0,40)]
            pil = Image.fromarray(base)
            buf = io.BytesIO()
            pil.save(buf, format='JPEG')
            image_bytes = buf.getvalue()
        res = await self.analyze_image(image_bytes)
        text = f"Crop health analysis: {res}"
        metadata = {"type":"crop_health", "timestamp": datetime.datetime.utcnow().isoformat(), "analysis": res}
        await self.save_memory(text, metadata)
        return res
