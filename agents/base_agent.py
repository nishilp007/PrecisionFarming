# agents/base_agent.py
import datetime
import random
from typing import Any, Dict
from chroma_memory import ChromaMemory

class BaseAgent:
    def __init__(self, name: str, memory: ChromaMemory):
        self.name = name
        self.memory = memory

    async def run_once(self, *args, **kwargs):
        """
        Implement in subclass. Should be async.
        """
        raise NotImplementedError

    async def save_memory(self, text: str, metadata: Dict[str, Any]):
        """
        Create a unique id and upsert to Chroma memory.
        """
        id = f"{self.name}-{int(datetime.datetime.utcnow().timestamp()*1000)}-{random.randint(0,9999)}"
        self.memory.add_memory(id=id, text=text, metadata=metadata)
