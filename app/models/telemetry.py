from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class TelemetryPing(BaseModel):
    device_id: str = Field(..., description="Unique identifier for the IoT device")
    soil_ph: float = Field(..., description="Soil pH level")
    npk_n: float = Field(..., description="Nitrogen level in mg/kg")
    npk_p: float = Field(..., description="Phosphorus level in mg/kg")
    npk_k: float = Field(..., description="Potassium level in mg/kg")
    moisture: float = Field(..., description="Soil moisture percentage")
    ambient_temp: float = Field(..., description="Ambient temperature in Celsius")
    
class TelemetryRecord(TelemetryPing):
    timestamp: str = Field(..., description="ISO 8601 formatted timestamp of ingestion")
