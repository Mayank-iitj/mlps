import {
  NetworkTopology,
  DashboardMetrics,
  Node,
  Link,
  Telemetry,
  Prediction,
  Threat,
  Incident,
  RecoveryRecommendation,
  CopilotMessage,
  CopilotResponse,
  SimulationResult,
  ReportResponse,
  SecurityScore,
  RCAAnalysis
} from './types';

const API_BASE = '/api';

async function fetchJson<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });

  if (!response.ok) {
    throw new Error(`API Error: ${response.status} ${response.statusText}`);
  }

  return response.json();
}

// Network endpoints
export async function getTopology(): Promise<NetworkTopology> {
  return fetchJson(`${API_BASE}/network/topology`);
}

export async function getNodes(): Promise<Node[]> {
  return fetchJson(`${API_BASE}/network/nodes`);
}

export async function getNode(nodeId: number): Promise<Node> {
  return fetchJson(`${API_BASE}/network/nodes/${nodeId}`);
}

export async function getLinks(): Promise<Link[]> {
  return fetchJson(`${API_BASE}/network/links`);
}

export async function getDashboardMetrics(): Promise<DashboardMetrics> {
  return fetchJson(`${API_BASE}/network/dashboard-metrics`);
}

// Telemetry endpoints
export async function getLatestTelemetry(nodeId?: number): Promise<Telemetry[]> {
  const params = nodeId ? `?node_id=${nodeId}` : '';
  return fetchJson(`${API_BASE}/telemetry/latest${params}`);
}

export async function getTelemetryHistory(nodeId: number, metric?: string, hours?: number): Promise<Telemetry[]> {
  const params = new URLSearchParams();
  if (metric) params.append('metric', metric);
  if (hours) params.append('hours', hours.toString());
  return fetchJson(`${API_BASE}/telemetry/history/${nodeId}?${params}`);
}

// Predictions endpoints
export async function getPredictions(nodeId?: number): Promise<Prediction[]> {
  const params = nodeId ? `?node_id=${nodeId}` : '';
  return fetchJson(`${API_BASE}/predictions${params}`);
}

export async function getCriticalPredictions(): Promise<any[]> {
  return fetchJson(`${API_BASE}/predictions/critical/list`);
}

// Security endpoints
export async function getThreats(): Promise<Threat[]> {
  return fetchJson(`${API_BASE}/security/threats`);
}

export async function getSecurityScore(): Promise<SecurityScore> {
  return fetchJson(`${API_BASE}/security/score`);
}

export async function getAttackGraph(): Promise<{ nodes: any[]; edges: any[] }> {
  return fetchJson(`${API_BASE}/security/attack-graph`);
}

// Copilot endpoints
export async function chatWithCopilot(message: string): Promise<CopilotResponse> {
  return fetchJson(`${API_BASE}/copilot/chat`, {
    method: 'POST',
    body: JSON.stringify({ message }),
  });
}

export async function getCopilotSuggestions(): Promise<string[]> {
  return fetchJson(`${API_BASE}/copilot/suggestions`);
}

// RCA endpoints
export async function getIncidents(): Promise<Incident[]> {
  return fetchJson(`${API_BASE}/rca/incidents`);
}

export async function analyzeIncident(incidentId: number): Promise<RCAAnalysis> {
  return fetchJson(`${API_BASE}/rca/analyze/${incidentId}`);
}

// Recovery endpoints
export async function getRecoveryRecommendations(): Promise<RecoveryRecommendation[]> {
  return fetchJson(`${API_BASE}/recovery/recommendations`);
}

export async function getPrioritizedRecommendations(): Promise<any[]> {
  return fetchJson(`${API_BASE}/recovery/prioritized`);
}

// Simulation endpoints
export async function runSimulation(mode: string, scenario: string): Promise<SimulationResult> {
  return fetchJson(`${API_BASE}/simulation/run`, {
    method: 'POST',
    body: JSON.stringify({ mode, scenario }),
  });
}

export async function getSimulationScenarios(): Promise<{ id: string; description: string }[]> {
  return fetchJson(`${API_BASE}/simulation/scenarios`);
}

export async function getSimulationTimeModes(): Promise<{ id: string; minutes: number }[]> {
  return fetchJson(`${API_BASE}/simulation/time-modes`);
}

// Reports endpoints
export async function generateReport(reportType: string): Promise<ReportResponse> {
  return fetchJson(`${API_BASE}/reports/generate`, {
    method: 'POST',
    body: JSON.stringify({ report_type: reportType, format: 'json' }),
  });
}

// Health check
export async function healthCheck(): Promise<{ status: string }> {
  return fetchJson(`${API_BASE}/health`);
}