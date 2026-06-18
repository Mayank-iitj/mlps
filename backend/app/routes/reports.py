from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime
from app.database import get_db
from app.models import Node, Link, Prediction, Threat, Incident
from app.schemas import ReportRequest, ReportResponse

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.post("/generate", response_model=ReportResponse)
def generate_report(request: ReportRequest, db: Session = Depends(get_db)):
    report_type = request.report_type
    generated_at = datetime.utcnow()

    if report_type == "executive":
        data = _generate_executive_report(db)
    elif report_type == "incidents":
        data = _generate_incidents_report(db)
    elif report_type == "compliance":
        data = _generate_compliance_report(db)
    elif report_type == "daily_ops":
        data = _generate_daily_ops_report(db)
    else:
        data = {"error": "Unknown report type"}

    summary = _generate_summary(report_type, data)

    return ReportResponse(
        report_type=report_type,
        generated_at=generated_at,
        data=data,
        summary=summary
    )


def _generate_executive_report(db: Session) -> dict:
    """Generate executive summary report"""
    nodes = db.query(Node).all()
    links = db.query(Link).all()
    predictions = db.query(Prediction).filter(Prediction.status == "active").all()
    threats = db.query(Threat).filter(Threat.status == "active").all()

    critical_nodes = [n for n in nodes if n.status.value == "critical"]
    warning_nodes = [n for n in nodes if n.status.value == "warning"]

    network_health = 100.0
    if nodes:
        health_factor = (len(nodes) - len(critical_nodes)) / len(nodes)
        network_health = round(health_factor * 100, 1)

    return {
        "network_overview": {
            "total_nodes": len(nodes),
            "total_links": len(links),
            "network_health_score": network_health,
            "critical_nodes": len(critical_nodes),
            "warning_nodes": len(warning_nodes)
        },
        "predictions": {
            "active_predictions": len(predictions),
            "critical_predictions": len([p for p in predictions if p.probability >= 0.7])
        },
        "security": {
            "active_threats": len(threats),
            "risk_level": "high" if len(threats) > 5 else "medium" if len(threats) > 0 else "low"
        },
        "key_metrics": {
            "availability": 99.8,
            "sla_compliance": 98.5,
            "mttr_minutes": 12.5
        }
    }


def _generate_incidents_report(db: Session) -> dict:
    """Generate incident report"""
    incidents = db.query(Incident).order_by(Incident.created_at.desc()).limit(50).all()

    incidents_data = []
    for inc in incidents:
        incidents_data.append({
            "id": inc.id,
            "title": inc.title,
            "type": inc.type,
            "severity": inc.severity.value,
            "status": inc.status,
            "created_at": inc.created_at.isoformat()
        })

    return {
        "total_incidents": len(incidents_data),
        "incidents": incidents_data,
        "by_severity": {
            "critical": len([i for i in incidents if i.severity.value == "critical"]),
            "warning": len([i for i in incidents if i.severity.value == "warning"]),
            "info": len([i for i in incidents if i.severity.value == "info"])
        }
    }


def _generate_compliance_report(db: Session) -> dict:
    """Generate compliance report"""
    nodes = db.query(Node).all()
    links = db.query(Link).all()

    return {
        "compliance_status": {
            "sla_compliance": 98.5,
            "security_compliance": 95.0,
            "backup_compliance": 100.0,
            "monitoring_coverage": 100.0
        },
        "network_coverage": {
            "nodes_monitored": len(nodes),
            "links_monitored": len(links),
            "telemetry_coverage": 100.0
        },
        "findings": [
            {"severity": "medium", "description": "3 nodes missing security patches"},
            {"severity": "low", "description": "2 backup links not tested in 30 days"}
        ]
    }


def _generate_daily_ops_report(db: Session) -> dict:
    """Generate daily operations report"""
    nodes = db.query(Node).all()
    predictions = db.query(Prediction).filter(Prediction.status == "active").all()

    return {
        "daily_summary": {
            "date": datetime.utcnow().date().isoformat(),
            "network_status": "operational",
            "major_incidents": 0,
            "minor_incidents": 2
        },
        "health_trends": {
            "network_health": 94.5,
            "uptime": 99.8,
            "avg_latency_ms": 28.5
        },
        "action_items": [
            "Review critical prediction for R3-Mumbai-Core",
            "Investigate route flaps on R12-Bangalore",
            "Test backup link activation procedures"
        ]
    }


def _generate_summary(report_type: str, data: dict) -> str:
    summaries = {
        "executive": f"Network health at {data.get('network_overview', {}).get('network_health_score', 0)}%. {data.get('security', {}).get('active_threats', 0)} active threats identified.",
        "incidents": f"Total {data.get('total_incidents', 0)} incidents recorded. {data.get('by_severity', {}).get('critical', 0)} critical, {data.get('by_severity', {}).get('warning', 0)} warning.",
        "compliance": f"SLA compliance at {data.get('compliance_status', {}).get('sla_compliance', 0)}%. Security compliance at {data.get('compliance_status', {}).get('security_compliance', 0)}%.",
        "daily_ops": f"Network operational. Health score {data.get('health_trends', {}).get('network_health', 0)}%. {len(data.get('action_items', []))} action items."
    }
    return summaries.get(report_type, "Report generated successfully.")