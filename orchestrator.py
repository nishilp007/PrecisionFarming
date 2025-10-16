# orchestrator.py
import asyncio
import signal
import datetime
from chroma_memory import ChromaMemory
from agents.sensor_agent import SensorAgent
from agents.weather_agent import WeatherAgent
from agents.crop_health_agent import CropHealthAgent
from agents.pest_agent import PestAgent
from agents.irrigation_agent import IrrigationAgent
from agents.booking_agent import BookingAgent
from booking_db import init_db, close_db


class Orchestrator:
    def __init__(self):
        # ✅ Updated Chroma memory (uses new client API from chromadb.PersistentClient)
        self.memory = ChromaMemory()

        # Initialize agents
        self.sensor_agent = SensorAgent(self.memory)
        self.weather_agent = WeatherAgent(self.memory)
        self.crop_agent = CropHealthAgent(self.memory)
        self.pest_agent = PestAgent(self.memory)
        self.irrigation_agent = IrrigationAgent(self.memory)
        self.booking_agent = BookingAgent(self.memory)

        self.tasks = []
        self.running = True

    async def start(self):
        """Start orchestrator loops + booking DB"""
        await init_db()
        loop = asyncio.get_running_loop()

        self.tasks.append(loop.create_task(self.sensor_loop()))
        self.tasks.append(loop.create_task(self.weather_loop()))
        self.tasks.append(loop.create_task(self.crop_loop()))
        self.tasks.append(loop.create_task(self.pest_loop()))
        self.tasks.append(loop.create_task(self.control_loop()))

    async def stop(self):
        """Stop all tasks + close DB"""
        self.running = False
        for t in self.tasks:
            t.cancel()
        await close_db()

    async def sensor_loop(self):
        """Loop for sensor agent"""
        while self.running:
            try:
                await self.sensor_agent.run_once()
                await asyncio.sleep(10)  # every 10 sec
            except asyncio.CancelledError:
                break

    async def weather_loop(self):
        """Loop for weather agent"""
        while self.running:
            try:
                await self.weather_agent.run_once()
                await asyncio.sleep(60)  # every 1 min
            except asyncio.CancelledError:
                break

    async def crop_loop(self):
        """Loop for crop health agent"""
        while self.running:
            try:
                await self.crop_agent.run_once()
                await asyncio.sleep(45)  # every 45 sec
            except asyncio.CancelledError:
                break

    async def pest_loop(self):
        """Loop for pest detection agent"""
        while self.running:
            try:
                await self.pest_agent.run_once()
                await asyncio.sleep(60)  # every 1 min
            except asyncio.CancelledError:
                break

    async def control_loop(self):
        """Main control loop: irrigation + auto booking"""
        while self.running:
            try:
                sensor_readings = await self.sensor_agent.run_once()
                weather = await self.weather_agent.get_forecast()
                crop_health = await self.crop_agent.run_once()

                decision = await self.irrigation_agent.decide(sensor_readings, crop_health, weather)
                print("[Control] Irrigation decision:", decision)

                # Auto-book if crop health is critical
                if crop_health.get("health_score", 1.0) < 0.2:
                    scheduled = datetime.datetime.utcnow() + datetime.timedelta(days=1)
                    bid = await self.booking_agent.create_booking(
                        "AutoScheduler",
                        "CropSpecialistVisit",
                        scheduled,
                        notes="Auto-scheduled due to low crop health"
                    )
                    print("[Control] Auto booking created:", bid)

                await asyncio.sleep(15)  # control every 15 sec
            except asyncio.CancelledError:
                break


async def main():
    orch = Orchestrator()
    await orch.start()

    try:
        while True:
            await asyncio.sleep(1)
    except (KeyboardInterrupt, SystemExit):
        print("Shutting down orchestrator...")
        await orch.stop()


if __name__ == "__main__":
    asyncio.run(main())
