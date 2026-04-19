from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import uuid

class TelemetryData(BaseModel):
    band_id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    zone_id: str
    heart_rate: int
    blood_pressure_systolic: int
    blood_pressure_diastolic: int
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ZoneStatus(BaseModel):
    zone_id: str
    density_count: int
    avg_heart_rate: float
    risk_score: float
    status: str # "NORMAL", "WARNING", "CRITICAL"
    recommendations: List[str]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
