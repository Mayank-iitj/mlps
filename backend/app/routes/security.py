from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import Threat, Node
from app.schemas import ThreatResponse, ThreatCreate

router = APIRouter(prefix="/api/security", tags=["Security"])


@router.get("/threats", response_model=List[ThreatResponse])
def get_threats(
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Threat)
    if status:
        query = query.filter(Threat.status == status)
    return query.all()


@router.get("/threats/{threat_id}", response_model=ThreatResponse)
def get_threat(threat_id: int, db: Session = Depends(get_db)):
    return db.query(Threat).filter(Threat.id == threat_id).first()


@router.post("/threats", response_model=ThreatResponse)
def create_threat(threat: ThreatCreate, db: Session = Depends(get_db)):
    db_threat = Threat(**threat.model_dump())
    db.add(db_threat)
    db.commit()
    db.refresh(db_threat)
    return db_threat


@router.get("/score")
def get_security_score(db: Session = Depends(get_db)):
    """Calculate overall security score"""
    threats = db.query(Threat).filter(Threat.status == "active").all()

    if not threats:
        return {"score": 100.0, "risk_level": "low", "active_threats": 0}

    # Calculate score based on threat severity
    total_score = sum(t.score for t in threats)
    avg_score = total_score / len(threats) if threats else 0

    # Invert: higher threat = lower security
    security_score = max(0, 100 - avg_score * 10)

    # Determine risk level
    if security_score >= 80:
        risk_level = "low"
    elif security_score >= 60:
        risk_level = "medium"
    elif security_score >= 40:
        risk_level = high = "high"
    else:
        risk_level = "critical"

    return {
        "score": round(security_score, 1),
        "risk_level": risk_level,
        "active_threats": len(threats),
        "threats_by_type": {t.type.value: 1 for t in threats}
    }


@router.get("/attack-graph")
def get_attack_graph(db: Session = Depends(get_db)):
    """Get visualization data for attack graph"""
    threats = db.query(Threat).filter(Threat.status == "active").all()

    nodes = []
    edges = []

    for i, threat in enumerate(threats):
        threat_node = {
            "id": f"threat-{threat.id}",
            "label": threat.title,
            "type": "threat",
            "threat_type": threat.type.value,
            "score": threat.score
        }
        nodes.append(threat_node)

        if threat.affected_node_id:
            nodes.append({
                "id": f"node-{threat.affected_node_id}",
                "label": f"Node {threat.affected_node_id}",
                "type": "target"
            })
            edges.append({
                "source": f"threat-{threat.id}",
                "target": f"node-{threat.affected_node_id}"
            })

    return {"nodes": nodes, "edges": edges}