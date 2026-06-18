from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Node, Link, NodeStatus, LinkStatus, Threat, Prediction
from app.schemas import (
    NodeResponse, LinkResponse, NetworkTopology,
    NodeCreate, LinkCreate, DashboardMetrics
)

router = APIRouter(prefix="/api/network", tags=["Network"])


@router.get("/topology", response_model=NetworkTopology)
def get_topology(db: Session = Depends(get_db)):
    nodes = db.query(Node).all()
    links = db.query(Link).all()
    return {"nodes": nodes, "links": links}


@router.get("/nodes", response_model=List[NodeResponse])
def get_nodes(db: Session = Depends(get_db)):
    return db.query(Node).all()


@router.get("/nodes/{node_id}", response_model=NodeResponse)
def get_node(node_id: int, db: Session = Depends(get_db)):
    return db.query(Node).filter(Node.id == node_id).first()


@router.post("/nodes", response_model=NodeResponse)
def create_node(node: NodeCreate, db: Session = Depends(get_db)):
    db_node = Node(**node.model_dump())
    db.add(db_node)
    db.commit()
    db.refresh(db_node)
    return db_node


@router.get("/links", response_model=List[LinkResponse])
def get_links(db: Session = Depends(get_db)):
    return db.query(Link).all()


@router.get("/links/{link_id}", response_model=LinkResponse)
def get_link(link_id: int, db: Session = Depends(get_db)):
    return db.query(Link).filter(Link.id == link_id).first()


@router.post("/links", response_model=LinkResponse)
def create_link(link: LinkCreate, db: Session = Depends(get_db)):
    db_link = Link(**link.model_dump())
    db.add(db_link)
    db.commit()
    db.refresh(db_link)
    return db_link


@router.get("/dashboard-metrics", response_model=DashboardMetrics)
def get_dashboard_metrics(db: Session = Depends(get_db)):
    total_nodes = db.query(Node).count()
    total_links = db.query(Link).count()
    critical_nodes = db.query(Node).filter(Node.status == NodeStatus.CRITICAL).count()
    warning_nodes = db.query(Node).filter(Node.status == NodeStatus.WARNING).count()

    # Calculate network health score
    if total_nodes > 0:
        health_factor = (total_nodes - critical_nodes) / total_nodes
        network_health_score = round(health_factor * 100, 1)
    else:
        network_health_score = 100.0

    # Risk score calculation based on critical nodes and active predictions
    active_predictions = db.query(Prediction).filter(
        Prediction.status == "active",
        Prediction.probability >= 0.7
    ).count()
    risk_score = round((critical_nodes * 10 + warning_nodes * 5 + active_predictions * 3), 1)
    if risk_score > 100:
        risk_score = 100.0

    # Calculate availability
    offline_nodes = db.query(Node).filter(Node.status == NodeStatus.OFFLINE).count()
    if total_nodes > 0:
        availability = round(((total_nodes - offline_nodes) / total_nodes) * 100, 2)
    else:
        availability = 100.0

    # SLA compliance based on availability
    sla_compliance = round(100 - (risk_score * 0.3), 2)

    # Dynamic active threats
    active_threats = db.query(Threat).filter(Threat.status == "active").count()

    # Dynamic predicted failures
    predicted_failures = db.query(Prediction).filter(
        Prediction.status == "active",
        Prediction.probability >= 0.7
    ).count()

    return DashboardMetrics(
        network_health_score=network_health_score,
        risk_score=risk_score,
        predicted_failures=predicted_failures,
        active_threats=active_threats,
        availability=availability,
        sla_compliance=sla_compliance,
        total_nodes=total_nodes,
        total_links=total_links,
        critical_nodes=critical_nodes,
        warning_nodes=warning_nodes
    )