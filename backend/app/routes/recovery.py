from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import RecoveryRecommendation, Incident, Node
from app.schemas import RecoveryRecommendationResponse, RecoveryRecommendationCreate

router = APIRouter(prefix="/api/recovery", tags=["Recovery Advisor"])

# Demo recommendations
DEMO_RECOMMENDATIONS = [
    {
        "action": "Reroute Traffic",
        "description": "Shift 34% traffic from R3-Mumbai-Core to backup path via R8-Delhi-Transit",
        "confidence": 0.87,
        "expected_improvement": 67.0,
        "risk_level": "low"
    },
    {
        "action": "Activate Backup Link",
        "description": "Enable MPLS-Backup-Path-Alpha for R7-Delhi-Edge redundancy",
        "confidence": 0.92,
        "expected_improvement": 45.0,
        "risk_level": "low"
    },
    {
        "action": "Load Balancing Plan",
        "description": "Distribute traffic across 3 parallel paths to prevent congestion",
        "confidence": 0.78,
        "expected_improvement": 52.0,
        "risk_level": "medium"
    },
    {
        "action": "Disable Flapping Route",
        "description": "Temporarily disable unstable BGP peering with AS 65001",
        "confidence": 0.85,
        "expected_improvement": 89.0,
        "risk_level": "medium"
    },
    {
        "action": "Rollback Configuration",
        "description": "Revert R12-Bangalore-Aggregator to config version 2.3.1",
        "confidence": 0.94,
        "expected_improvement": 73.0,
        "risk_level": "low"
    },
    {
        "action": "Enable Traffic Engineering",
        "description": "Activate TE tunnels for critical Mumbai-Delhi traffic",
        "confidence": 0.81,
        "expected_improvement": 58.0,
        "risk_level": "medium"
    }
]


@router.get("/recommendations", response_model=List[RecoveryRecommendationResponse])
def get_recommendations(
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(RecoveryRecommendation)
    if status:
        query = query.filter(RecoveryRecommendation.status == status)
    return query.all()


@router.get("/recommendations/{rec_id}", response_model=RecoveryRecommendationResponse)
def get_recommendation(rec_id: int, db: Session = Depends(get_db)):
    return db.query(RecoveryRecommendation).filter(RecoveryRecommendation.id == rec_id).first()


@router.post("/recommendations", response_model=RecoveryRecommendationResponse)
def create_recommendation(rec: RecoveryRecommendationCreate, db: Session = Depends(get_db)):
    db_rec = RecoveryRecommendation(**rec.model_dump())
    db.add(db_rec)
    db.commit()
    db.refresh(db_rec)
    return db_rec


@router.get("/prioritized")
def get_prioritized_recommendations(db: Session = Depends(get_db)):
    """Get prioritized recovery actions sorted by confidence and impact"""
    recommendations = db.query(RecoveryRecommendation).filter(
        RecoveryRecommendation.status == "pending"
    ).all()

    # If no database recommendations, return demo ones
    if not recommendations:
        result = []
        for i, rec in enumerate(DEMO_RECOMMENDATIONS):
            result.append({
                "id": i + 1,
                "priority": i + 1,
                **rec
            })
        return result

    # Sort by confidence and expected improvement
    sorted_recs = sorted(
        recommendations,
        key=lambda x: (x.confidence, x.expected_improvement or 0),
        reverse=True
    )

    return [{
        "id": r.id,
        "action": r.action,
        "description": r.description,
        "confidence": r.confidence,
        "expected_improvement": r.expected_improvement,
        "risk_level": r.risk_level
    } for r in sorted_recs]