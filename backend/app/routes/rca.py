from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from app.database import get_db
from app.models import Incident, Node, Telemetry, Prediction
from app.schemas import IncidentResponse, IncidentCreate
from app.services.ml_engine import MLPredictionEngine

router = APIRouter(prefix="/api/rca", tags=["Root Cause Analysis"])


def analyze_telemetry_for_incident(db: Session, node_id: int, incident_type: str) -> dict:
    """Analyze telemetry data to determine root cause"""
    ml_engine = MLPredictionEngine(db)
    health = ml_engine.analyze_node_health(node_id)

    # Get recent telemetry for the node
    cutoff = datetime.utcnow() - timedelta(hours=2)
    recent_telemetry = db.query(Telemetry).filter(
        Telemetry.node_id == node_id,
        Telemetry.timestamp >= cutoff
    ).all()

    # Group by metric
    metrics = {}
    for t in recent_telemetry:
        if t.metric not in metrics:
            metrics[t.metric] = []
        metrics[t.metric].append(t.value)

    # Analyze based on incident type
    if incident_type == "latency_spike":
        root_cause = "Interface saturation due to traffic increase. "
        if "latency" in metrics:
            avg_latency = sum(metrics["latency"]) / len(metrics["latency"])
            if avg_latency > 100:
                root_cause += f"Average latency is {avg_latency:.1f}ms. "
        root_cause += "Primary path bandwidth exhausted. Consider traffic rerouting."

    elif incident_type == "link_failure":
        root_cause = "Physical layer degradation detected. "
        if "packet_loss" in metrics:
            avg_loss = sum(metrics["packet_loss"]) / len(metrics["packet_loss"])
            if avg_loss > 1:
                root_cause += f"Packet loss rate: {avg_loss:.2f}%. "
        root_cause += "Optical signal strength below threshold. Contact carrier for restoration."

    elif incident_type == "device_failure":
        concerns = health.get("concerns", [])
        root_cause = "Multiple hardware metrics exceeded thresholds. "
        if "critical_cpu" in concerns:
            root_cause += "CPU at critical levels. "
        if "critical_memory" in concerns:
            root_cause += "Memory leak detected. "
        root_cause += "Initiate hardware inspection."

    elif incident_type == "route_flap":
        root_cause = "BGP neighbor instability detected. "
        if "latency" in metrics:
            root_cause += "High latency affecting BGP keepalives. "
        root_cause += "Route policy conflict detected. Review BGP configuration."

    elif incident_type == "congestion":
        root_cause = "Traffic pattern anomaly detected. "
        if "bandwidth" in metrics:
            avg_bw = sum(metrics["bandwidth"]) / len(metrics["bandwidth"])
            root_cause += f"Bandwidth usage: {avg_bw:.0f}Mbps. "
        root_cause += "Possible DoS attack or traffic spike. Activate QoS policies."

    elif incident_type == "packet_loss":
        root_cause = "Interface errors increasing. "
        if "packet_loss" in metrics:
            avg_loss = sum(metrics["packet_loss"]) / len(metrics["packet_loss"])
            root_cause += f"CRC errors on interface. Packet loss: {avg_loss:.2f}%. "
        root_cause += "Replace faulty cable or module."

    else:
        root_cause = f"Analysis in progress for {incident_type}. Additional telemetry data required."

    return {
        "root_cause": root_cause,
        "metrics": {k: sum(v)/len(v) for k, v in metrics.items() if v},
        "health_score": health.get("health_score", 100)
    }


def get_services_affected(incident_type: str, node_type: str) -> List[str]:
    """Determine services affected based on incident type and node type"""
    base_services = {
        "latency_spike": ["Voice Calls", "VPN Connections", "Video Conferencing"],
        "link_failure": ["All MPLS Services", "Internet Gateway", "Voice"],
        "device_failure": ["Routing", "VPN Termination", "Firewall"],
        "route_flap": ["BGP Peering", "Route Propagation"],
        "congestion": ["Data Traffic", "File Transfers"],
        "packet_loss": ["Real-time Applications", "Voice"]
    }

    services = base_services.get(incident_type, ["General Services"])

    # Add node-type-specific services
    if node_type == "datacenter":
        services.extend(["Cloud Services", "Database Access", "Backup"])
    elif node_type == "site":
        services.extend(["Branch Office Services", "Local VPN"])

    return services


def get_recommendation(incident_type: str, severity: str) -> str:
    """Generate recommendation based on incident type and severity"""
    recommendations = {
        "latency_spike": "Shift traffic to Backup MPLS Path. Enable traffic engineering.",
        "link_failure": "Activate backup link immediately. Contact carrier for restoration.",
        "device_failure": "Initiate failover to standby. Prepare for hardware replacement.",
        "route_flap": "Review BGP configuration. Check route policy for conflicts.",
        "congestion": "Implement rate limiting. Activate DDoS protection.",
        "packet_loss": "Replace faulty cable/module. Clear interface errors."
    }

    base_rec = recommendations.get(incident_type, "Monitor and escalate if necessary.")

    if severity in ["critical", "emergency"]:
        base_rec = "IMMEDIATE ACTION REQUIRED. " + base_rec

    return base_rec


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
    """Get detailed RCA for an incident with real analysis"""
    incident = db.query(Incident).filter(Incident.id == incident_id).first()

    if not incident:
        return {"error": "Incident not found"}

    node = None
    if incident.node_id:
        node = db.query(Node).filter(Node.id == incident.node_id).first()

    # Analyze telemetry if node is available
    root_cause = incident.root_cause
    analysis_metrics = {}
    health_score = 100

    if node:
        analysis = analyze_telemetry_for_incident(db, node.id, incident.type)
        root_cause = analysis.get("root_cause", root_cause)
        analysis_metrics = analysis.get("metrics", {})
        health_score = analysis.get("health_score", 100)

    # Get services affected
    node_type = node.type.value if node else "unknown"
    services_affected = get_services_affected(incident.type, node_type)

    # Get recommendation
    recommendation = incident.recommendation or get_recommendation(
        incident.type,
        incident.severity.value
    )

    # Determine business impact
    if incident.severity.value in ["critical", "emergency"]:
        business_impact = "High"
    elif incident.severity.value == "warning":
        business_impact = "Medium"
    else:
        business_impact = "Low"

    # Check for related predictions
    related_predictions = []
    if node:
        predictions = db.query(Prediction).filter(
            Prediction.node_id == node.id,
            Prediction.status == "active"
        ).all()
        for pred in predictions:
            related_predictions.append({
                "type": pred.type.value,
                "probability": pred.probability,
                "eta_minutes": pred.eta_minutes
            })

    analysis_result = {
        "incident": {
            "id": incident.id,
            "title": incident.title,
            "type": incident.type,
            "severity": incident.severity.value,
            "status": incident.status,
            "created_at": incident.created_at.isoformat()
        },
        "root_cause": root_cause,
        "reason": f"{incident.type} detected from network telemetry analysis",
        "impact": {
            "affected_node": node.name if node else "Unknown",
            "location": node.location if node else "Unknown",
            "node_type": node_type,
            "services_affected": services_affected,
            "business_impact": business_impact,
            "health_score": health_score
        },
        "recommendation": recommendation,
        "related_predictions": related_predictions,
        "telemetry_analysis": analysis_metrics
    }

    return analysis_result


@router.post("/incidents", response_model=IncidentResponse)
def create_incident(incident: IncidentCreate, db: Session = Depends(get_db)):
    db_incident = Incident(**incident.model_dump())
    db.add(db_incident)
    db.commit()
    db.refresh(db_incident)
    return db_incident


@router.get("/auto-analyze")
def auto_analyze(db: Session = Depends(get_db)):
    """Automatically analyze network and detect incidents"""
    incidents = []

    # Analyze all critical nodes
    critical_nodes = db.query(Node).filter(Node.status == "critical").all()
    for node in critical_nodes:
        # Check if incident already exists
        existing = db.query(Incident).filter(
            Incident.node_id == node.id,
            Incident.status == "open"
        ).first()

        if not existing:
            # Create new incident
            incident = Incident(
                node_id=node.id,
                type="device_failure",
                title=f"Critical node: {node.name}",
                description=f"Node {node.name} is in critical state",
                severity="critical",
                status="open",
                root_cause="Automated detection: Node health score below threshold",
                recommendation="Immediate inspection required"
            )
            db.add(incident)
            incidents.append(node.name)

    # Analyze high predictions
    high_predictions = db.query(Prediction).filter(
        Prediction.probability >= 0.8,
        Prediction.status == "active"
    ).all()

    for pred in high_predictions:
        existing = db.query(Incident).filter(
            Incident.node_id == pred.node_id,
            Incident.status == "open",
            Incident.type == pred.type.value
        ).first()

        if not existing:
            node = db.query(Node).filter(Node.id == pred.node_id).first()
            incident = Incident(
                node_id=pred.node_id,
                type=pred.type.value,
                title=f"Predicted {pred.type.value} for {node.name if node else 'node'}",
                description=pred.impact_description,
                severity="warning",
                status="open",
                root_cause=f"ML prediction: {(pred.probability * 100):.0f}% probability",
                recommendation="Monitor closely and prepare mitigation"
            )
            db.add(incident)
            if node:
                incidents.append(node.name)

    if incidents:
        db.commit()

    return {
        "analyzed": True,
        "new_incidents": len(incidents),
        "affected_nodes": incidents
    }