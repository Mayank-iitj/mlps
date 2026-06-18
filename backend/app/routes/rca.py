from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import Incident, Node
from app.schemas import IncidentResponse, IncidentCreate

router = APIRouter(prefix="/api/rca", tags=["Root Cause Analysis"])


@router.get("/incidents", response_model=List[IncidentResponse])
def get_incidents(
    status: Optional[str] = None,
    severity: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Incident)
    if status:
        query = query.filter(Incident.status == status)
    if severity:
        query = query.filter(Incident.severity == severity)
    return query.order_by(Incident.created_at.desc()).all()


@router.get("/incidents/{incident_id}", response_model=IncidentResponse)
def get_incident(incident_id: int, db: Session = Depends(get_db)):
    return db.query(Incident).filter(Incident.id == incident_id).first()


@router.get("/analyze/{incident_id}")
def analyze_incident(incident_id: int, db: Session = Depends(get_db)):
    """Get detailed RCA for an incident"""
    incident = db.query(Incident).filter(Incident.id == incident_id).first()

    if not incident:
        return {"error": "Incident not found"}

    node = None
    if incident.node_id:
        node = db.query(Node).filter(Node.id == incident.node_id).first()

    # Generate analysis based on incident type
    analysis = {
        "incident": {
            "id": incident.id,
            "title": incident.title,
            "type": incident.type,
            "severity": incident.severity.value,
            "status": incident.status
        },
        "root_cause": incident.root_cause or "Analysis in progress...",
        "reason": _get_incident_reason(incident.type),
        "impact": {
            "affected_node": node.name if node else "Unknown",
            "location": node.location if node else "Unknown",
            "services_affected": _get_services_affected(incident.type),
            "business_impact": "High" if incident.severity.value in ["critical", "emergency"] else "Medium"
        },
        "recommendation": incident.recommendation or _get_recommendation(incident.type)
    }

    return analysis


@router.post("/incidents", response_model=IncidentResponse)
def create_incident(incident: IncidentCreate, db: Session = Depends(get_db)):
    db_incident = Incident(**incident.model_dump())
    db.add(db_incident)
    db.commit()
    db.refresh(db_incident)
    return db_incident


def _get_incident_reason(incident_type: str) -> str:
    reasons = {
        "latency_spike": "Interface saturation due to traffic increase of 217%. Primary path bandwidth exhausted.",
        "link_failure": "Physical layer degradation detected. Optical signal strength below threshold.",
        "device_failure": "Multiple hardware metrics exceeded thresholds. Memory leak detected.",
        "route_flap": "BGP neighbor instability. Route policy conflict detected.",
        "congestion": "Traffic pattern anomaly. DoS attempt in progress.",
        "packet_loss": "Interface errors increasing. CRC errors on Gig0/2."
    }
    return reasons.get(incident_type, "Analysis in progress...")


def _get_services_affected(incident_type: str) -> List[str]:
    services = {
        "latency_spike": ["Voice Calls", "VPN Connections", "Video Conferencing"],
        "link_failure": ["All MPLS Services", "Internet Gateway", "Voice"],
        "device_failure": ["Routing", "VPN Termination", "Firewall"],
        "route_flap": ["BGP Peering", "Route Propagation"],
        "congestion": ["Data Traffic", "File Transfers"],
        "packet_loss": ["Real-time Applications", "Voice"]
    }
    return services.get(incident_type, ["General Services"])


def _get_recommendation(incident_type: str) -> str:
    recommendations = {
        "latency_spike": "Shift 34% traffic to Backup MPLS Path. Enable traffic engineering.",
        "link_failure": "Activate backup link immediately. Contact carrier for restoration.",
        "device_failure": "Initiate failover to standby. Prepare for hardware replacement.",
        "route_flap": "Review BGP configuration. Check route policy for conflicts.",
        "congestion": "Implement rate limiting. Activate DDoS protection.",
        "packet_loss": "Replace faulty cable/module. Clear interface errors."
    }
    return recommendations.get(incident_type, "Monitor and escalate if necessary.")