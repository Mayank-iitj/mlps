from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import Prediction, Node
from app.schemas import PredictionResponse, PredictionCreate

router = APIRouter(prefix="/api/predictions", tags=["Predictions"])


@router.get("", response_model=List[PredictionResponse])
def get_predictions(
    status: Optional[str] = None,
    node_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Prediction).filter(Prediction.status == "active")

    if node_id:
        query = query.filter(Prediction.node_id == node_id)

    return query.all()


@router.get("/{prediction_id}", response_model=PredictionResponse)
def get_prediction(prediction_id: int, db: Session = Depends(get_db)):
    return db.query(Prediction).filter(Prediction.id == prediction_id).first()


@router.get("/node/{node_id}", response_model=List[PredictionResponse])
def get_node_predictions(node_id: int, db: Session = Depends(get_db)):
    return db.query(Prediction).filter(
        Prediction.node_id == node_id,
        Prediction.status == "active"
    ).all()


@router.post("", response_model=PredictionResponse)
def create_prediction(prediction: PredictionCreate, db: Session = Depends(get_db)):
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