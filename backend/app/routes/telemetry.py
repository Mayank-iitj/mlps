from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from datetime import datetime, timedelta
from app.database import get_db
from app.models import Telemetry, Node
from app.schemas import TelemetryResponse, TelemetryCreate

router = APIRouter(prefix="/api/telemetry", tags=["Telemetry"])


@router.get("/latest", response_model=List[TelemetryResponse])
def get_latest_telemetry(
    node_id: Optional[int] = None,
    limit: int = Query(default=100, le=1000),
    db: Session = Depends(get_db)
):
    query = db.query(Telemetry).order_by(desc(Telemetry.timestamp))
    if node_id:
        query = query.filter(Telemetry.node_id == node_id)
    return query.limit(limit).all()


@router.get("/history/{node_id}", response_model=List[TelemetryResponse])
def get_telemetry_history(
    node_id: int,
    metric: Optional[str] = None,
    hours: int = Query(default=24, le=168),
    db: Session = Depends(get_db)
):
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    query = db.query(Telemetry).filter(
        Telemetry.node_id == node_id,
        Telemetry.timestamp >= cutoff
    ).order_by(Telemetry.timestamp)

    if metric:
        query = query.filter(Telemetry.metric == metric)

    return query.all()


@router.post("/ingest", response_model=TelemetryResponse)
def ingest_telemetry(data: TelemetryCreate, db: Session = Depends(get_db)):
    telemetry = Telemetry(**data.model_dump())
    db.add(telemetry)
    db.commit()
    db.refresh(telemetry)
    return telemetry


@router.get("/metrics-summary/{node_id}")
def get_metrics_summary(node_id: int, db: Session = Depends(get_db)):
    """Get latest values for all metrics for a node"""
    latest = {}
    metrics = ["cpu", "memory", "temperature", "latency", "packet_loss", "bandwidth"]

    for metric in metrics:
        result = db.query(Telemetry).filter(
            Telemetry.node_id == node_id,
            Telemetry.metric == metric
        ).order_by(desc(Telemetry.timestamp)).first()

        if result:
            latest[metric] = {
                "value": result.value,
                "unit": result.unit,
                "timestamp": result.timestamp
            }

    return latest