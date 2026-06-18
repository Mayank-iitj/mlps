from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime
from enum import Enum


# Enums
class NodeTypeEnum(str, Enum):
    ROUTER = "router"
    SWITCH = "switch"
    EDGE_DEVICE = "edge_device"
    SITE = "site"
    DATACENTER = "datacenter"


class NodeStatusEnum(str, Enum):
    HEALTHY = "healthy"
    WARNING = "warning"
    CRITICAL = "critical"
    OFFLINE = "offline"


class LinkTypeEnum(str, Enum):
    MPLS_LINK = "mpls_link"
    VPN_TUNNEL = "vpn_tunnel"
    ROUTING_PATH = "routing_path"


class LinkStatusEnum(str, Enum):
    ACTIVE = "active"
    DEGRADED = "degraded"
    FAILED = "failed"


class PredictionTypeEnum(str, Enum):
    LINK_FAILURE = "link_failure"
    DEVICE_FAILURE = "device_failure"
    CONGESTION = "congestion"
    ROUTE_INSTABILITY = "route_instability"
    BANDWIDTH_EXHAUSTION = "bandwidth_exhaustion"
    PACKET_LOSS = "packet_loss"


class ThreatTypeEnum(str, Enum):
    ROUTE_HIJACKING = "route_hijacking"
    ROUTE_LEAK = "route_leak"
    UNAUTHORIZED_AD = "unauthorized_ad"
    CONFIG_DRIFT = "config_drift"
    SUSPICIOUS_TRAFFIC = "suspicious_traffic"
    LATERAL_MOVEMENT = "lateral_movement"
    COMPROMISED_DEVICE = "compromised_device"
    ABNORMAL_ROUTING = "abnormal_routing"


class IncidentSeverityEnum(str, Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"
    EMERGENCY = "emergency"


# Base Schemas
class NodeBase(BaseModel):
    name: str
    type: NodeTypeEnum
    status: NodeStatusEnum = NodeStatusEnum.HEALTHY
    location: Optional[str] = None
    region: Optional[str] = None
    ip_address: Optional[str] = None
    metadata: dict = {}


class NodeCreate(NodeBase):
    pass


class NodeResponse(NodeBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class LinkBase(BaseModel):
    name: str
    source_id: int
    target_id: int
    type: LinkTypeEnum
    status: LinkStatusEnum = LinkStatusEnum.ACTIVE
    bandwidth_mbps: Optional[float] = None
    latency_ms: Optional[float] = None
    utilization_percent: float = 0.0


class LinkCreate(LinkBase):
    pass


class LinkResponse(LinkBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class TelemetryBase(BaseModel):
    node_id: int
    metric: str
    value: float
    unit: Optional[str] = None


class TelemetryCreate(TelemetryBase):
    pass


class TelemetryResponse(TelemetryBase):
    id: int
    timestamp: datetime

    class Config:
        from_attributes = True


class PredictionBase(BaseModel):
    node_id: int
    type: PredictionTypeEnum
    probability: float
    confidence: float
    eta_minutes: Optional[float] = None
    impact_score: float = 0.0
    impact_description: Optional[str] = None
    status: str = "active"


class PredictionCreate(PredictionBase):
    pass


class PredictionResponse(PredictionBase):
    id: int
    created_at: datetime
    node: Optional[NodeResponse] = None

    class Config:
        from_attributes = True


class IncidentBase(BaseModel):
    node_id: Optional[int] = None
    type: str
    title: str
    description: Optional[str] = None
    severity: IncidentSeverityEnum
    status: str = "open"
    root_cause: Optional[str] = None
    recommendation: Optional[str] = None


class IncidentCreate(IncidentBase):
    pass


class IncidentResponse(IncidentBase):
    id: int
    created_at: datetime
    resolved_at: Optional[datetime] = None
    node: Optional[NodeResponse] = None

    class Config:
        from_attributes = True


class ThreatBase(BaseModel):
    type: ThreatTypeEnum
    title: str
    description: Optional[str] = None
    score: float
    status: str = "active"
    affected_node_id: Optional[int] = None
    attack_vector: Optional[str] = None
    mitigation: Optional[str] = None


class ThreatCreate(ThreatBase):
    pass


class ThreatResponse(ThreatBase):
    id: int
    created_at: datetime
    affected_node: Optional[NodeResponse] = None

    class Config:
        from_attributes = True


class RecoveryRecommendationBase(BaseModel):
    incident_id: Optional[int] = None
    node_id: Optional[int] = None
    action: str
    description: Optional[str] = None
    confidence: float
    expected_improvement: Optional[float] = None
    risk_level: Optional[str] = None
    status: str = "pending"


class RecoveryRecommendationCreate(RecoveryRecommendationBase):
    pass


class RecoveryRecommendationResponse(RecoveryRecommendationBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Composite Schemas
class NetworkTopology(BaseModel):
    nodes: List[NodeResponse]
    links: List[LinkResponse]


class DashboardMetrics(BaseModel):
    network_health_score: float
    risk_score: float
    predicted_failures: int
    active_threats: int
    availability: float
    sla_compliance: float
    total_nodes: int
    total_links: int
    critical_nodes: int
    warning_nodes: int


class TelemetryHistoryParams(BaseModel):
    node_id: int
    metric: str
    hours: int = 24


class SimulationRequest(BaseModel):
    mode: str  # +15m, +30m, +1h, +6h, +24h
    scenario: str  # traffic_spike, router_failure, fiber_cut, link_congestion


class SimulationResult(BaseModel):
    mode: str
    scenario: str
    predicted_impact: dict
    affected_sites: List[str]
    recovery_time_minutes: float
    alternative_routes: List[dict]


class CopilotMessage(BaseModel):
    message: str
    context: Optional[dict] = None


class CopilotResponse(BaseModel):
    response: str
    suggestions: List[str] = []
    actions: List[dict] = []


class ReportRequest(BaseModel):
    report_type: str  # executive, incidents, compliance, daily_ops
    format: str = "json"  # json, pdf


class ReportResponse(BaseModel):
    report_type: str
    generated_at: datetime
    data: dict
    summary: str


# Auth Schemas
class UserCreate(BaseModel):
    username: str
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: str
    is_active: bool

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None