from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import RecoveryRecommendation, Incident, Node, Link, Prediction, NodeStatus
from app.schemas import RecoveryRecommendationResponse, RecoveryRecommendationCreate
from app.services.ml_engine import MLPredictionEngine

router = APIRouter(prefix="/api/recovery", tags=["Recovery Advisor"])


def generate_recovery_recommendations(db: Session) -> List[dict]:
    """Generate recovery recommendations based on network state"""
    recommendations = []

    # Get critical nodes
    critical_nodes = db.query(Node).filter(Node.status == NodeStatus.CRITICAL).all()
    for node in critical_nodes:
        ml_engine = MLPredictionEngine(db)
        health = ml_engine.analyze_node_health(node.id)

        # Generate recommendation based on health issues
        concerns = health.get("concerns", [])

        if "critical_cpu" in concerns or "critical_memory" in concerns:
            recommendations.append({
                "action": "Device Inspection Required",
                "description": f"Critical resource usage on {node.name}. Immediate inspection required.",
                "confidence": 0.92,
                "expected_improvement": 85.0,
                "risk_level": "high",
                "node_id": node.id
            })

        if "critical_temperature" in concerns:
            recommendations.append({
                "action": "Cooling System Check",
                "description": f"Temperature alert on {node.name}. Check cooling systems immediately.",
                "confidence": 0.88,
                "expected_improvement": 70.0,
                "risk_level": "high",
                "node_id": node.id
            })

    # Get high utilization links
    congested_links = db.query(Link).filter(
        Link.utilization_percent > 75,
        Link.status == "active"
    ).all()

    for link in congested_links:
        source = db.query(Node).filter(Node.id == link.source_id).first()
        target = db.query(Node).filter(Node.id == link.target_id).first()

        recommendations.append({
            "action": "Traffic Reroute",
            "description": f"High utilization ({link.utilization_percent:.0f}%) on {link.name}. Consider rerouting traffic.",
            "confidence": 0.85,
            "expected_improvement": 60.0,
            "risk_level": "medium",
            "node_id": link.source_id
        })

    # Get high-probability predictions
    predictions = db.query(Prediction).filter(
        Prediction.status == "active",
        Prediction.probability >= 0.7
    ).all()

    for pred in predictions:
        node = db.query(Node).filter(Node.id == pred.node_id).first()

        if pred.type.value == "device_failure":
            recommendations.append({
                "action": "Preventive Maintenance",
                "description": f"High failure probability for {node.name if node else 'node'}. Schedule preventive maintenance.",
                "confidence": pred.confidence,
                "expected_improvement": pred.impact_score * 10,
                "risk_level": "high",
                "node_id": pred.node_id
            })
        elif pred.type.value == "congestion":
            recommendations.append({
                "action": "Load Balancing",
                "description": f"Congestion predicted on {node.name if node else 'node'}. Implement load balancing.",
                "confidence": pred.confidence,
                "expected_improvement": 55.0,
                "risk_level": "medium",
                "node_id": pred.node_id
            })

    # Get open incidents
    open_incidents = db.query(Incident).filter(Incident.status == "open").all()

    for incident in open_incidents:
        if incident.severity.value in ["critical", "emergency"]:
            recommendations.append({
                "action": "Incident Response",
                "description": f"Critical incident: {incident.title}. Immediate response required.",
                "confidence": 0.95,
                "expected_improvement": 90.0,
                "risk_level": "high",
                "incident_id": incident.id,
                "node_id": incident.node_id
            })

    # Add backup activation recommendations
    recommendations.append({
        "action": "Backup Link Test",
        "description": "Test backup MPLS links to ensure failover capability",
        "confidence": 0.78,
        "expected_improvement": 45.0,
        "risk_level": "low"
    })

    recommendations.append({
        "action": "Configuration Backup",
        "description": "Backup router configurations before any changes",
        "confidence": 0.99,
        "expected_improvement": 100.0,
        "risk_level": "low"
    })

    return recommendations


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
    """Get prioritized recovery actions based on real network analysis"""
    # First, get database recommendations
    db_recommendations = db.query(RecoveryRecommendation).filter(
        RecoveryRecommendation.status == "pending"
    ).all()

    # Generate new dynamic recommendations
    dynamic_recommendations = generate_recovery_recommendations(db)

    # Combine both
    all_recommendations = []

    for rec in db_recommendations:
        all_recommendations.append({
            "id": rec.id,
            "action": rec.action,
            "description": rec.description,
            "confidence": rec.confidence,
            "expected_improvement": rec.expected_improvement,
            "risk_level": rec.risk_level,
            "priority": rec.confidence * (rec.expected_improvement or 0) / 100
        })

    for i, rec in enumerate(dynamic_recommendations):
        all_recommendations.append({
            "id": 1000 + i,
            "action": rec["action"],
            "description": rec["description"],
            "confidence": rec["confidence"],
            "expected_improvement": rec["expected_improvement"],
            "risk_level": rec["risk_level"],
            "priority": rec["confidence"] * (rec["expected_improvement"] or 0) / 100
        })

    # Sort by priority
    all_recommendations.sort(key=lambda x: x["priority"], reverse=True)

    # Add priority ranking
    result = []
    for i, rec in enumerate(all_recommendations):
        result.append({
            "priority": i + 1,
            **{k: v for k, v in rec.items() if k != "priority"}
        })

    return result