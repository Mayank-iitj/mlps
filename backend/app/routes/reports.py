from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from app.database import get_db
from app.models import Node, Link, Prediction, Threat, Incident, Telemetry, NodeStatus
from app.schemas import ReportRequest, ReportResponse

router = APIRouter(prefix="/api/reports", tags=["Reports"])


def calculate_network_health(db: Session) -> float:
    """Calculate actual network health score"""
    nodes = db.query(Node).all()
    if not nodes:
        return 100.0

    total = len(nodes)
    critical = len([n for n in nodes if n.status == NodeStatus.CRITICAL])
    warning = len([n for n in nodes if n.status == NodeStatus.WARNING])
    offline = len([n for n in nodes if n.status == NodeStatus.OFFLINE])

    # Weighted health calculation
    health = (total - critical * 2 - warning - offline) / total * 100
    return round(max(0, health), 1)


def get_network_metrics(db: Session) -> dict:
    """Get actual network metrics"""
    nodes = db.query(Node).all()
    links = db.query(Link).all()
    predictions = db.query(Prediction).filter(Prediction.status == "active").all()
    threats = db.query(Threat).filter(Threat.status == "active").all()
    incidents = db.query(Incident).filter(Incident.status == "open").all()

    critical_nodes = [n for n in nodes if n.status == NodeStatus.CRITICAL]
    warning_nodes = [n for n in nodes if n.status == NodeStatus.WARNING]
    offline_nodes = [n for n in nodes if n.status == NodeStatus.OFFLINE]

    # Calculate availability
    if nodes:
        availability = round((len(nodes) - len(offline_nodes)) / len(nodes) * 100, 2)
    else:
        availability = 100.0

    # Calculate SLA based on incidents
    critical_incidents = len([i for i in incidents if i.severity.value == "critical"])
    sla = max(0, 100 - (critical_incidents * 5))

    # Calculate MTTR (Mean Time To Resolve) based on resolved incidents
    cutoff = datetime.utcnow() - timedelta(days=7)
    resolved = db.query(Incident).filter(
        Incident.status == "closed",
        Incident.resolved_at != None,
        Incident.resolved_at >= cutoff
    ).all()

    mttr = 0
    if resolved:
        total_time = sum([
            (i.resolved_at - i.created_at).total_seconds() / 60
            for i in resolved if i.resolved_at and i.created_at
        ])
        mttr = round(total_time / len(resolved), 1)

    # Get average latency
    cutoff = datetime.utcnow() - timedelta(hours=1)
    latency_data = db.query(func.avg(Telemetry.value)).filter(
        Telemetry.metric == "latency",
        Telemetry.timestamp >= cutoff
    ).scalar()

    avg_latency = round(latency_data, 1) if latency_data else 0

    return {
        "total_nodes": len(nodes),
        "critical_nodes": len(critical_nodes),
        "warning_nodes": len(warning_nodes),
        "offline_nodes": len(offline_nodes),
        "healthy_nodes": len(nodes) - len(critical_nodes) - len(warning_nodes) - len(offline_nodes),
        "total_links": len(links),
        "active_predictions": len(predictions),
        "critical_predictions": len([p for p in predictions if p.probability >= 0.7]),
        "active_threats": len(threats),
        "open_incidents": len(incidents),
        "availability": availability,
        "sla_compliance": round(sla, 1),
        "mttr_minutes": mttr,
        "avg_latency_ms": avg_latency
    }


@router.post("/generate", response_model=ReportResponse)
def generate_report(request: ReportRequest, db: Session = Depends(get_db)):
    """Generate reports with real data"""
    report_type = request.report_type
    generated_at = datetime.utcnow()

    if report_type == "executive":
        data = generate_executive_report(db)
    elif report_type == "incidents":
        data = generate_incidents_report(db)
    elif report_type == "compliance":
        data = generate_compliance_report(db)
    elif report_type == "daily_ops":
        data = generate_daily_ops_report(db)
    else:
        data = {"error": "Unknown report type"}

    summary = generate_summary(report_type, data)

    return ReportResponse(
        report_type=report_type,
        generated_at=generated_at,
        data=data,
        summary=summary
    )


def generate_executive_report(db: Session) -> dict:
    """Generate executive summary report with real data"""
    metrics = get_network_metrics(db)
    nodes = db.query(Node).all()
    links = db.query(Link).all()
    predictions = db.query(Prediction).filter(Prediction.status == "active").all()
    threats = db.query(Threat).filter(Threat.status == "active").all()

    # Get critical node details
    critical_details = []
    for node in nodes:
        if node.status == NodeStatus.CRITICAL:
            critical_details.append({
                "name": node.name,
                "location": node.location,
                "type": node.type.value,
                "ip": node.ip_address
            })

    # Get top predictions
    top_predictions = []
    for pred in sorted(predictions, key=lambda p: p.probability, reverse=True)[:5]:
        node = db.query(Node).filter(Node.id == pred.node_id).first()
        top_predictions.append({
            "node": node.name if node else "Unknown",
            "type": pred.type.value,
            "probability": pred.probability,
            "eta_minutes": pred.eta_minutes
        })

    # Get threats by type
    threat_types = {}
    for threat in threats:
        t = threat.type.value
        threat_types[t] = threat_types.get(t, 0) + 1

    health_score = calculate_network_health(db)

    # Determine risk level
    if health_score >= 80:
        risk_level = "low"
    elif health_score >= 60:
        risk_level = "medium"
    elif health_score >= 40:
        risk_level = "high"
    else:
        risk_level = "critical"

    return {
        "network_overview": {
            "total_nodes": metrics["total_nodes"],
            "total_links": metrics["total_links"],
            "network_health_score": health_score,
            "risk_level": risk_level,
            "critical_nodes": metrics["critical_nodes"],
            "warning_nodes": metrics["warning_nodes"],
            "healthy_nodes": metrics["healthy_nodes"]
        },
        "predictions": {
            "active_predictions": metrics["active_predictions"],
            "critical_predictions": metrics["critical_predictions"],
            "top_predictions": top_predictions
        },
        "security": {
            "active_threats": metrics["active_threats"],
            "threats_by_type": threat_types,
            "risk_level": risk_level
        },
        "key_metrics": {
            "availability": metrics["availability"],
            "sla_compliance": metrics["sla_compliance"],
            "mttr_minutes": metrics["mttr_minutes"],
            "avg_latency_ms": metrics["avg_latency_ms"]
        },
        "critical_nodes": critical_details[:10]
    }


def generate_incidents_report(db: Session) -> dict:
    """Generate incident report with real data"""
    incidents = db.query(Incident).order_by(Incident.created_at.desc()).limit(100).all()

    incidents_data = []
    for inc in incidents:
        node = db.query(Node).filter(Node.id == inc.node_id).first() if inc.node_id else None
        incidents_data.append({
            "id": inc.id,
            "title": inc.title,
            "type": inc.type,
            "node": node.name if node else None,
            "severity": inc.severity.value,
            "status": inc.status,
            "created_at": inc.created_at.isoformat(),
            "resolved_at": inc.resolved_at.isoformat() if inc.resolved_at else None,
            "root_cause": inc.root_cause
        })

    # Group by severity
    by_severity = {
        "critical": len([i for i in incidents if i.severity.value == "critical"]),
        "warning": len([i for i in incidents if i.severity.value == "warning"]),
        "info": len([i for i in incidents if i.severity.value == "info"]),
        "emergency": len([i for i in incidents if i.severity.value == "emergency"])
    }

    # Group by status
    by_status = {
        "open": len([i for i in incidents if i.status == "open"]),
        "closed": len([i for i in incidents if i.status == "closed"]),
        "investigating": len([i for i in incidents if i.status == "investigating"])
    }

    return {
        "total_incidents": len(incidents_data),
        "incidents": incidents_data,
        "by_severity": by_severity,
        "by_status": by_status
    }


def generate_compliance_report(db: Session) -> dict:
    """Generate compliance report with real data"""
    metrics = get_network_metrics(db)
    nodes = db.query(Node).all()
    links = db.query(Link).all()
    threats = db.query(Threat).filter(Threat.status == "active").all()

    # Calculate compliance metrics
    sla_compliance = metrics["sla_compliance"]

    # Security compliance based on active threats
    if threats:
        security_compliance = max(0, 100 - len(threats) * 5)
    else:
        security_compliance = 100.0

    # Backup compliance (simplified - assume all datacenters have backups)
    dc_count = len([n for n in nodes if n.type.value == "datacenter"])
    backup_compliance = 100.0 if dc_count > 0 else 0

    # Monitoring coverage
    nodes_with_telemetry = db.query(func.count(func.distinct(Telemetry.node_id))).scalar() or 0
    monitoring_coverage = round((nodes_with_telemetry / len(nodes)) * 100, 1) if nodes else 100.0

    # Generate findings
    findings = []

    if metrics["critical_nodes"] > 0:
        findings.append({
            "severity": "critical",
            "description": f"{metrics['critical_nodes']} nodes in critical state requiring immediate attention"
        })

    if metrics["active_threats"] > 0:
        findings.append({
            "severity": "high",
            "description": f"{metrics['active_threats']} active security threats detected"
        })

    if monitoring_coverage < 100:
        findings.append({
            "severity": "medium",
            "description": f"Monitoring coverage at {monitoring_comverage}% - {len(nodes) - nodes_with_telemetry} nodes without telemetry"
        })

    if sla_compliance < 95:
        findings.append({
            "severity": "medium",
            "description": f"SLA compliance at {sla_compliance}% - below target of 95%"
        })

    if not findings:
        findings.append({
            "severity": "info",
            "description": "All compliance metrics within acceptable ranges"
        })

    return {
        "compliance_status": {
            "sla_compliance": sla_compliance,
            "security_compliance": security_compliance,
            "backup_compliance": backup_compliance,
            "monitoring_coverage": monitoring_coverage
        },
        "network_coverage": {
            "nodes_monitored": nodes_with_telemetry,
            "total_nodes": len(nodes),
            "links_monitored": len(links),
            "telemetry_coverage": monitoring_coverage
        },
        "findings": findings
    }


def generate_daily_ops_report(db: Session) -> dict:
    """Generate daily operations report with real data"""
    metrics = get_network_metrics(db)

    # Get today's incidents
    today = datetime.utcnow().date()
    today_incidents = db.query(Incident).filter(
        func.date(Incident.created_at) == today
    ).all()

    # Categorize incidents
    major_incidents = len([i for i in today_incidents if i.severity.value in ["critical", "emergency"]])
    minor_incidents = len([i for i in today_incidents if i.severity.value in ["warning", "info"]])

    # Get action items based on network state
    action_items = []

    if metrics["critical_nodes"] > 0:
        action_items.append(f"Review {metrics['critical_nodes']} critical nodes")

    if metrics["active_predictions"] > 0:
        action_items.append(f"Investigate {metrics['critical_predictions']} critical predictions")

    if metrics["active_threats"] > 0:
        action_items.append(f"Review {metrics['active_threats']} active security threats")

    if metrics["open_incidents"] > 0:
        action_items.append(f"Resolve {metrics['open_incidents']} open incidents")

    if not action_items:
        action_items.append("Continue standard monitoring")

    # Network status
    if metrics["critical_nodes"] > 0:
        network_status = "degraded"
    elif metrics["warning_nodes"] > 0:
        network_status = "warning"
    else:
        network_status = "operational"

    return {
        "daily_summary": {
            "date": today.isoformat(),
            "network_status": network_status,
            "major_incidents": major_incidents,
            "minor_incidents": minor_incidents
        },
        "health_trends": {
            "network_health": metrics.get("network_overview", {}).get("network_health_score", 0),
            "uptime": metrics["availability"],
            "avg_latency_ms": metrics["avg_latency_ms"]
        },
        "action_items": action_items,
        "metrics": metrics
    }


def generate_summary(report_type: str, data: dict) -> str:
    """Generate human-readable summary"""
    if report_type == "executive":
        health = data.get("network_overview", {}).get("network_health_score", 0)
        threats = data.get("security", {}).get("active_threats", 0)
        return f"Network health at {health}%. {threats} active threats identified. {data.get('key_metrics', {}).get('availability', 0)}% availability."

    elif report_type == "incidents":
        total = data.get("total_incidents", 0)
        critical = data.get("by_severity", {}).get("critical", 0)
        warning = data.get("by_severity", {}).get("warning", 0)
        return f"Total {total} incidents recorded. {critical} critical, {warning} warning."

    elif report_type == "compliance":
        sla = data.get("compliance_status", {}).get("sla_compliance", 0)
        security = data.get("compliance_status", {}).get("security_compliance", 0)
        return f"SLA compliance at {sla}%. Security compliance at {security}%."

    elif report_type == "daily_ops":
        status = data.get("daily_summary", {}).get("network_status", "unknown")
        health = data.get("health_trends", {}).get("network_health", 0)
        actions = len(data.get("action_items", []))
        return f"Network {status}. Health score {health}%. {actions} action items."

    return "Report generated successfully."