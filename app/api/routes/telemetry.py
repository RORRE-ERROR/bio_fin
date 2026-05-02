from fastapi import APIRouter, HTTPException, status
from fastapi.responses import StreamingResponse
from app.models.telemetry import TelemetryPing, TelemetryRecord
from datetime import datetime, timezone
from firebase_admin import db
import logging
import json
import asyncio

router = APIRouter(prefix="/telemetry", tags=["telemetry"])
logger = logging.getLogger(__name__)

@router.get("/stream-analysis")
async def stream_analysis():
    """
    Mock SSE endpoint for testing the dashboard.
    Simulates the pipeline: Parsing -> Summarising -> AI Analysis -> Complete
    """
    async def event_generator():
        stages = [
            {"stage": "Parsing", "status": "In Progress", "detail": "Reading raw telemetry data..."},
            {"stage": "Parsing", "status": "Complete", "detail": "Parsed 60 records."},
            {"stage": "Summarising", "status": "In Progress", "detail": "Aggregating hourly means..."},
            {"stage": "Summarising", "status": "Complete", "detail": "Mean Temp: 31.2°C, Moisture: 55%"},
            {"stage": "AI Analysis", "status": "In Progress", "detail": "Consulting Sensory, Risk, and Market agents..."},
            {"stage": "AI Analysis", "status": "Complete", "detail": "Received Ledger"},
            {"stage": "Final", "status": "Complete", "risk_level": "Medium", "critical_action": "Increase irrigation by 15% due to forecasted dry spell."}
        ]
        for event in stages:
            await asyncio.sleep(2) # Simulate processing time
            yield f"data: {json.dumps(event)}\n\n"
            
    return StreamingResponse(event_generator(), media_type="text/event-stream")

@router.post("/ingest", response_model=TelemetryRecord, status_code=status.HTTP_201_CREATED)
async def ingest_telemetry(ping: TelemetryPing):
    """
    Ingest a telemetry ping from an IoT device.
    Appends a server-side timestamp and saves to Firebase Realtime Database.
    """
    try:
        # Create full record with timestamp
        current_time = datetime.now(timezone.utc).isoformat()
        record = TelemetryRecord(
            **ping.model_dump(),
            timestamp=current_time
        )
        
        # Save to Firebase Realtime Database
        # Data is stored under /telemetry/{device_id}/{auto_generated_key}
        ref = db.reference(f"telemetry/{ping.device_id}")
        ref.push(record.model_dump())
        
        return record
        
    except ValueError as ve:
         logger.error(f"Validation error during ingestion: {ve}")
         raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        logger.error(f"Failed to save telemetry data: {e}")
        # Not exposing full error to client for security
        raise HTTPException(status_code=500, detail="Internal server error while saving telemetry")
