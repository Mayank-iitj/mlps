from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from app.database import get_db
from app.models import Node, Prediction, Link, Threat, Incident, Telemetry
from app.schemas import PredictionResponse, PredictionCreate
from app.services.ml_engine import MLPredictionEngine

router = APIRouter(prefix="/api/predictions", tags=["Predictions"])


@router.get("", response_model=List[PredictionResponse])
def get_predictions(
    status: Optional[str] = None,
    node_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Get predictions with optional filtering"""
    query = db.query(Prediction).filter(Prediction.status == "active")

    if node_id:
        query = query.filter(Prediction.node_id == node_id)

    return query.all()


@router.get("/generate")
def generate_predictions(db: Session = Depends(get_db)):
    """Generate new predictions using ML engine"""
    ml_engine = MLPredictionEngine(db)

    # Clear old predictions
    db.query(Prediction).delete()
    db.commit()

    # Generate new predictions
    predictions = ml_engine.generate_all_predictions()

    created = []
    for pred_data in predictions:
        pred = Prediction(
            node_id=pred_data["node_id"],
            type=pred_data["type"],
            probability=pred_data["probability"],
            confidence=pred_data["confidence"],
            eta_minutes=pred_data["eta_minutes"],
            impact_score=pred_data["impact_score"],
            impact_description=pred_data["impact_description"],
            status="active"
        )
        db.add(pred)
        created.append(pred)

    db.commit()

    # Update node statuses based on predictions
    for pred in created:
        if pred.probability > 0.7:
            node = db.query(Node).filter(Node.id == pred.node_id).first()
            if node:
                if pred.probability > 0.85:
                    node.status = "critical"
                else:
                    node.status = "warning"
        db.commit()

    return {
        "generated": len(created),
        "predictions": [
            {
                "node_id": p.node_id,
                "type": p.type.value,
                "probability": p.probability,
                "confidence": p.confidence,
                "eta_minutes": p.eta_minutes
            }
            for p in created
        ]
    }


@router.get("/{prediction_id}", response_model=PredictionResponse)
def get_prediction(prediction_id: int, db: Session = Depends(get_db)):
    """Get specific prediction"""
    return db.query(Prediction).filter(Prediction.id == prediction_id).first()


@router.get("/node/{node_id}", response_model=List[PredictionResponse])
def get_node_predictions(node_id: int, db: Session = Depends(get_db)):
    """Get predictions for a specific node"""
    return db.query(Prediction).filter(
        Prediction.node_id == node_id,
        Prediction.status == "active"
    ).all()


@router.post("", response_model=PredictionResponse)
def create_prediction(prediction: PredictionCreate, db: Session = Depends(get_db)):
    """Create a new prediction"""
    db_prediction = Prediction(**prediction.model_dump())
    db.add(db_prediction)
    db.commit()
    db.refresh(db_prediction)
    return db_prediction


@router.get("/critical/list")
def get_critical_predictions(db: Session = Depends(get_db)):
    """Get predictions with probability > 70%"""
    critical = db.query(Prediction).filter(
        Prediction.probability >= 0.7,
        Prediction.status == "active"
    ).all()

    result = []
    for p in critical:
        node = db.query(Node).filter(Node.id == p.node_id).first()
        result.append({
            "id": p.id,
            "node_id": p.node_id,
            "node_name": node.name if node else "Unknown",
            "type": p.type.value,
            "probability": p.probability,
            "confidence": p.confidence,
            "eta_minutes": p.eta_minutes,
            "impact_score": p.impact_score,
            "impact_description": p.impact_description
        })

    return result


@router.get("/analyze/{node_id}")
def analyze_node(node_id: int, db: Session = Depends(get_db)):
    """Analyze a specific node and generate predictions"""
    ml_engine = MLPredictionEngine(db)
    node = db.query(Node).filter(Node.id == node_id).first()

    if not node:
        return {"error": "Node not found"}

    # Get health analysis
    health = ml_engine.analyze_node_health(node_id)

    # Get existing predictions
    predictions = db.query(Prediction).filter(
        Prediction.node_id == node_id,
        Prediction.status == "active"
    ).all()

    # Get related telemetry
    cutoff = datetime.utcnow() - timedelta(hours=2)
    recent_telemetry = db.query(Telemetry).filter(
        Telemetry.node_id == node_id,
        Telemetry.timestamp >= cutoff
    ).all()

    # Group telemetry by metric
    metrics = {}
    for t in recent_telemetry:
        if t.metric not in metrics:
            metrics[t.metric] = []
        metrics[t.metric].append(t.value)

    avg_metrics = {k: sum(v)/len(v) for k, v in metrics.items() if v}

    return {
        "node": {
            "id": node.id,
            "name": node.name,
            "location": node.location,
            "type": node.type.value,
            "status": node.status.value
        },
        "health_analysis": health,
        "current_metrics": avg_metrics,
        "predictions": [
            {
                "id": p.id,
                "type": p.type.value,
                "probability": p.probability,
                "confidence": p.confidence,
                "eta_minutes": p.eta_minutes,
                "impact_description": p.impact_description
            }
            for p in predictions
        ]
    }