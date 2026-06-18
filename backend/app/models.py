from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class NodeType(str, enum.Enum):
    ROUTER = "router"
    SWITCH = "switch"
    EDGE_DEVICE = "edge_device"
    SITE = "site"
    DATACENTER = "datacenter"


class NodeStatus(str, enum.Enum):
    HEALTHY = "healthy"
    WARNING = "warning"
    CRITICAL = "critical"
    OFFLINE = "offline"


class LinkType(str, enum.Enum):
    MPLS_LINK = "mpls_link"
    VPN_TUNNEL = "vpn_tunnel"
    ROUTING_PATH = "routing_path"


class LinkStatus(str, enum.Enum):
    ACTIVE = "active"
    DEGRADED = "degraded"
    FAILED = "failed"


class PredictionType(str, enum.Enum):
    LINK_FAILURE = "link_failure"
    DEVICE_FAILURE = "device_failure"
    CONGESTION = "congestion"
    ROUTE_INSTABILITY = "route_instability"
    BANDWIDTH_EXHAUSTION = "bandwidth_exhaustion"
    PACKET_LOSS = "packet_loss"


class ThreatType(str, enum.Enum):
    ROUTE_HIJACKING = "route_hijacking"
    ROUTE_LEAK = "route_leak"
    UNAUTHORIZED_AD = "unauthorized_ad"
    CONFIG_DRIFT = "config_drift"
    SUSPICIOUS_TRAFFIC = "suspicious_traffic"
    LATERAL_MOVEMENT = "lateral_movement"
    COMPROMISED_DEVICE = "compromised_device"
    ABNORMAL_ROUTING = "abnormal_routing"


class IncidentSeverity(str, enum.Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"
    EMERGENCY = "emergency"


class Node(Base):
    __tablename__ = "nodes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    type = Column(SQLEnum(NodeType), nullable=False)
    status = Column(SQLEnum(NodeStatus), default=NodeStatus.HEALTHY)
    location = Column(String, nullable=True)
    region = Column(String, nullable=True)
    ip_address = Column(String, nullable=True)
    metadata = Column(JSON, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    telemetry = relationship("Telemetry", back_populates="node")
    predictions = relationship("Prediction", back_populates="node")
    incidents = relationship("Incident", back_populates="node")
    threats = relationship("Threat", back_populates="affected_node")


class Link(Base):
    __tablename__ = "links"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    source_id = Column(Integer, ForeignKey("nodes.id"), nullable=False)
    target_id = Column(Integer, ForeignKey("nodes.id"), nullable=False)
    type = Column(SQLEnum(LinkType), nullable=False)
    status = Column(SQLEnum(LinkStatus), default=LinkStatus.ACTIVE)
    bandwidth_mbps = Column(Float, nullable=True)
    latency_ms = Column(Float, nullable=True)
    utilization_percent = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    source = relationship("Node", foreign_keys=[source_id])
    target = relationship("Node", foreign_keys=[target_id])


class Telemetry(Base):
    __tablename__ = "telemetry"

    id = Column(Integer, primary_key=True, index=True)
    node_id = Column(Integer, ForeignKey("nodes.id"), nullable=False)
    metric = Column(String, nullable=False)
    value = Column(Float, nullable=False)
    unit = Column(String, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)

    node = relationship("Node", back_populates="telemetry")


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    node_id = Column(Integer, ForeignKey("nodes.id"), nullable=False)
    type = Column(SQLEnum(PredictionType), nullable=False)
    probability = Column(Float, nullable=False)
    confidence = Column(Float, nullable=False)
    eta_minutes = Column(Float, nullable=True)
    impact_score = Column(Float, default=0.0)
    impact_description = Column(Text, nullable=True)
    status = Column(String, default="active")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    node = relationship("Node", back_populates="predictions")


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)
    node_id = Column(Integer, ForeignKey("nodes.id"), nullable=True)
    type = Column(String, nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    severity = Column(SQLEnum(IncidentSeverity), nullable=False)
    status = Column(String, default="open")
    root_cause = Column(Text, nullable=True)
    recommendation = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    node = relationship("Node", back_populates="incidents")


class Threat(Base):
    __tablename__ = "threats"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(SQLEnum(ThreatType), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    score = Column(Float, nullable=False)
    status = Column(String, default="active")
    affected_node_id = Column(Integer, ForeignKey("nodes.id"), nullable=True)
    attack_vector = Column(Text, nullable=True)
    mitigation = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    affected_node = relationship("Node", back_populates="threats")


class RecoveryRecommendation(Base):
    __tablename__ = "recovery_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"), nullable=True)
    node_id = Column(Integer, ForeignKey("nodes.id"), nullable=True)
    action = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    confidence = Column(Float, nullable=False)
    expected_improvement = Column(Float, nullable=True)
    risk_level = Column(String, nullable=True)
    status = Column(String, default="pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="operator")
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String, nullable=False)
    resource = Column(String, nullable=True)
    details = Column(JSON, nullable=True)
    ip_address = Column(String, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())