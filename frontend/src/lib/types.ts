// Type definitions for MPLS Guardian AI

export type NodeType = 'router' | 'switch' | 'edge_device' | 'site' | 'datacenter';
export type NodeStatus = 'healthy' | 'warning' | 'critical' | 'offline';
export type LinkType = 'mpls_link' | 'vpn_tunnel' | 'routing_path';
export type LinkStatus = 'active' | 'degraded' | 'failed';
export type PredictionType = 'link_failure' | 'device_failure' | 'congestion' | 'route_instability' | 'bandwidth_exhaustion' | 'packet_loss';
export type ThreatType = 'route_hijacking' | 'route_leak' | 'unauthorized_ad' | 'config_drift' | 'suspicious_traffic' | 'lateral_movement' | 'compromised_device' | 'abnormal_routing';
export type IncidentSeverity = 'info' | 'warning' | 'critical' | 'emergency';

export interface Node {
  id: number;
  name: string;
  type: NodeType;
  status: NodeStatus;
  location: string | null;
  region: string | null;
  ip_address: string | null;
  metadata: Record<string, any>;
  created_at: string;
  updated_at: string | null;
}

export interface Link {
  id: number;
  name: string;
  source_id: number;
  target_id: number;
  type: LinkType;
  status: LinkStatus;
  bandwidth_mbps: number | null;
  latency_ms: number | null;
  utilization_percent: number;
  created_at: string;
  source?: Node;
  target?: Node;
}

export interface Telemetry {
  id: number;
  node_id: number;
  metric: string;
  value: number;
  unit: string | null;
  timestamp: string;
}

export interface Prediction {
  id: number;
  node_id: number;
  type: PredictionType;
  probability: number;
  confidence: number;
  eta_minutes: number | null;
  impact_score: number;
  impact_description: string | null;
  status: string;
  created_at: string;
  node?: Node;
}

export interface Threat {
  id: number;
  type: ThreatType;
  title: string;
  description: string | null;
  score: number;
  status: string;
  affected_node_id: number | null;
  attack_vector: string | null;
  mitigation: string | null;
  created_at: string;
  affected_node?: Node;
}

export interface Incident {
  id: number;
  node_id: number | null;
  type: string;
  title: string;
  description: string | null;
  severity: IncidentSeverity;
  status: string;
  root_cause: string | null;
  recommendation: string | null;
  created_at: string;
  resolved_at: string | null;
  node?: Node;
}

export interface RecoveryRecommendation {
  id: number;
  incident_id: number | null;
  node_id: number | null;
  action: string;
  description: string | null;
  confidence: number;
  expected_improvement: number | null;
  risk_level: string | null;
  status: string;
  created_at: string;
}

export interface NetworkTopology {
  nodes: Node[];
  links: Link[];
}

export interface DashboardMetrics {
  network_health_score: number;
  risk_score: number;
  predicted_failures: number;
  active_threats: number;
  availability: number;
  sla_compliance: number;
  total_nodes: number;
  total_links: number;
  critical_nodes: number;
  warning_nodes: number;
}

export interface CopilotMessage {
  message: string;
  context?: Record<string, any>;
}

export interface CopilotResponse {
  response: string;
  suggestions: string[];
  actions: any[];
}

export interface SimulationResult {
  mode: string;
  scenario: string;
  predicted_impact: Record<string, any>;
  affected_sites: string[];
  recovery_time_minutes: number;
  alternative_routes: any[];
}

export interface ReportResponse {
  report_type: string;
  generated_at: string;
  data: Record<string, any>;
  summary: string;
}

export interface SecurityScore {
  score: number;
  risk_level: string;
  active_threats: number;
  threats_by_type: Record<string, number>;
}

export interface RCAAnalysis {
  incident: Record<string, any>;
  root_cause: string;
  reason: string;
  impact: Record<string, any>;
  recommendation: string;
}

// React Flow node types
export interface FlowNode {
  id: string;
  position: { x: number; y: number };
  data: { label: string; node: Node };
  type: string;
}

export interface FlowEdge {
  id: string;
  source: string;
  target: string;
  data?: { status: LinkStatus; utilization: number };
}