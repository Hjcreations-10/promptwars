from fastapi import FastAPI
from typing import List, Dict
from datetime import datetime
from collections import defaultdict
import asyncio
import uuid

from models import TelemetryData, ZoneStatus
from db_service import db
from ml_service import ml_service

from contextlib import asynccontextmanager

# In-memory buffer for recent telemetry (cleared frequently to ensure privacy)
telemetry_buffer: Dict[str, List[TelemetryData]] = defaultdict(list)
# Mock zone densities
zone_densities: Dict[str, int] = defaultdict(int)
# Lock for thread-safe buffer operations
buffer_lock = asyncio.Lock()

async def continuous_processor():
    """Continuous background loop for real-time stream processing"""
    global telemetry_buffer
    while True:
        await asyncio.sleep(1.0) # Process batches every 1 second
        
        async with buffer_lock:
            if not telemetry_buffer:
                continue
            # Make a copy of current data to process
            current_batch = dict(telemetry_buffer)
            telemetry_buffer.clear()
            
        for zone_id, records in current_batch.items():
            if not records:
                continue
                
            # 1. Analyze Data (Vertex AI Mock)
            current_density = zone_densities.get(zone_id, 0)
            risk_score = await ml_service.predict_risk(records, current_density)
            
            # 2. Determine Status & Recommendations
            status = "NORMAL"
            if risk_score > 0.8:
                status = "CRITICAL"
            elif risk_score > 0.5:
                status = "WARNING"
                
            recommendations = ml_service.generate_recommendations(risk_score, zone_id)
            avg_hr = sum(r.heart_rate for r in records) / len(records)
            
            # 3. Update State (Firestore Mock)
            zone_status = ZoneStatus(
                zone_id=zone_id,
                density_count=current_density,
                avg_heart_rate=round(avg_hr, 1),
                risk_score=round(risk_score, 2),
                status=status,
                recommendations=recommendations,
                timestamp=datetime.utcnow()
            )
            await db.update_zone_status(zone_status)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Create background task
    task = asyncio.create_task(continuous_processor())
    yield
    # Shutdown: Cancel task
    task.cancel()

app = FastAPI(title="GhostSignal AI API", version="1.0", lifespan=lifespan)

@app.post("/ingest")
async def ingest_telemetry(data: List[TelemetryData]):
    """Ingest high-frequency wearable data with zero lag"""
    async with buffer_lock:
        for item in data:
            telemetry_buffer[item.zone_id].append(item)
    return {"status": "accepted", "count": len(data)}

@app.post("/update_density")
async def update_density(zone_id: str, count: int):
    """Update density for a zone"""
    zone_densities[zone_id] = count
    return {"status": "updated"}

@app.get("/zones", response_model=List[ZoneStatus])
async def get_zone_status():
    """Endpoint for Dashboard to fetch real-time state"""
    return await db.get_all_zones()

