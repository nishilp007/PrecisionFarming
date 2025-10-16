# agents/__init__.py
# Export agent names for convenience
from .base_agent import BaseAgent
from .sensor_agent import SensorAgent
from .weather_agent import WeatherAgent
from .crop_health_agent import CropHealthAgent
from .pest_agent import PestAgent
from .irrigation_agent import IrrigationAgent
from .booking_agent import BookingAgent

__all__ = [
    "BaseAgent",
    "SensorAgent",
    "WeatherAgent",
    "CropHealthAgent",
    "PestAgent",
    "IrrigationAgent",
    "BookingAgent",
]
