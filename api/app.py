"""
MPLS Guardian AI - Vercel Serverless API
Adapted for Vercel's Python runtime
"""
import json
import os
import sqlite3
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import random

# Try to import Vercel Runtime
try:
    from vercel_runtime import VercelRuntime
    vercel_runtime = VercelRuntime()
except ImportError:
    vercel_runtime = None

# Database path
DB_PATH = "/tmp/mpls_guardian.db" if os.environ.get("VERCEL") else "./mpls_guardian.db"

# Initialize database on cold start
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Create tables
    c.execute('''CREATE TABLE IF NOT EXISTS nodes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        type TEXT NOT NULL,
        status TEXT DEFAULT 'healthy',
        location TEXT,
        region TEXT,
        ip_address TEXT,
        metadata TEXT DEFAULT '{}',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS links (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        source_id INTEGER,
        target_id INTEGER,
        type TEXT NOT NULL,
        status TEXT DEFAULT 'active',
        bandwidth_mbps REAL,
        latency_ms REAL,
        utilization_percent REAL DEFAULT 0.0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS telemetry (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        node_id INTEGER,
        metric TEXT NOT NULL,
        value REAL NOT NULL,
        unit TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        node_id INTEGER,
        type TEXT NOT NULL,
        probability REAL NOT NULL,
        confidence REAL NOT NULL,
        eta_minutes REAL,
        impact_score REAL DEFAULT 0.0,
        impact_description TEXT,
        status TEXT DEFAULT 'active',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS threats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type TEXT NOT NULL,
        title TEXT NOT NULL,
        description TEXT,
        score REAL NOT NULL,
        status TEXT DEFAULT 'active',
        affected_node_id INTEGER,
        attack_vector TEXT,
        mitigation TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS incidents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        node_id INTEGER,
        type TEXT NOT NULL,
        title TEXT NOT NULL,
        description TEXT,
        severity TEXT NOT NULL,
        status TEXT DEFAULT 'open',
        root_cause TEXT,
        recommendation TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        resolved_at TIMESTAMP
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS recovery_recommendations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        incident_id INTEGER,
        node_id INTEGER,
        action TEXT NOT NULL,
        description TEXT,
        confidence REAL NOT NULL,
        expected_improvement REAL,
        risk_level TEXT,
        status TEXT DEFAULT 'pending',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')

    conn.commit()

    # Check if we need to seed data
    c.execute("SELECT COUNT(*) FROM nodes")
    if c.fetchone()[0] == 0:
        seed_data(c, conn)

    conn.close()

def seed_data(c, conn):
    """Seed synthetic data for demo"""
    # Indian cities
    cities = {
        "Mumbai": {"region": "West"},
        "Delhi": {"region": "North"},
        "Bangalore": {"region": "South"},
        "Chennai": {"region": "South"},
        "Kolkata": {"region": "East"},
        "Hyderabad": {"region": "South"},
        "Pune": {"region": "West"},
    }

    # Core routers
    core_routers = [
        ("R1-Mumbai-Core", "router", "Mumbai", "10.0.1.1"),
        ("R2-Delhi-Core", "router", "Delhi", "10.0.2.1"),
        ("R3-Bangalore-Core", "router", "Bangalore", "10.0.3.1"),
        ("R4-Chennai-Core", "router", "Chennai", "10.0.4.1"),
        ("R5-Kolkata-Core", "router", "Kolkata", "10.0.5.1"),
    ]

    for name, ntype, location, ip in core_routers:
        status = "critical" if name == "R3-Bangalore-Core" else "healthy"
        c.execute("INSERT INTO nodes (name, type, status, location, region, ip_address) VALUES (?, ?, ?, ?, ?, ?)",
                  (name, ntype, status, location, cities[location]["region"], ip))

    # Aggregation routers
    agg_routers = [
        ("R6-Hyderabad-Aggregator", "router", "Hyderabad"),
        ("R7-Pune-Aggregator", "router", "Pune"),
    ]

    for name, ntype, location in agg_routers:
        c.execute("INSERT INTO nodes (name, type, status, location, region, ip_address) VALUES (?, ?, ?, ?, ?, ?)",
                  (name, ntype, "warning", location, cities[location]["region"], f"10.0.{random.randint(10,99)}.1"))

    # Datacenters
    c.execute("INSERT INTO nodes (name, type, status, location, region, ip_address) VALUES (?, ?, ?, ?, ?, ?)",
              ("DC1-Mumbai", "datacenter", "healthy", "Mumbai", "West", "10.100.1.1"))
    c.execute("INSERT INTO nodes (name, type, status, location, region, ip_address) VALUES (?, ?, ?, ?, ?, ?)",
              ("DC2-Bangalore", "datacenter", "healthy", "Bangalore", "South", "10.100.2.1"))

    # Branch sites
    branches = [
        ("Pune-Branch-12", "Pune"),
        ("Mumbai-Branch-08", "Mumbai"),
        ("Delhi-Branch-15", "Delhi"),
        ("Bangalore-Branch-03", "Bangalore"),
        ("Chennai-Branch-07", "Chennai"),
    ]

    for name, location in branches:
        c.execute("INSERT INTO nodes (name, type, status, location, region, ip_address) VALUES (?, ?, ?, ?, ?, ?)",
                  (name, "site", random.choice(["healthy", "healthy", "warning"]), location, cities[location]["region"], f"10.1.{random.randint(1,255)}.1"))

    conn.commit()

    # Get node IDs
    c.execute("SELECT id, name FROM nodes")
    node_map = {name: id for id, name in c.fetchall()}

    # Create links
    c.execute("SELECT id FROM nodes WHERE name LIKE '%Core%'")
    core_ids = [r[0] for r in c.fetchall()]

    c.execute("SELECT id FROM nodes WHERE name LIKE '%Aggregator%'")
    agg_ids = [r[0] for r in c.fetchall()]

    # Core mesh links
    for i, src in enumerate(core_ids):
        for tgt in core_ids[i+1:]:
            c.execute("INSERT INTO links (name, source_id, target_id, type, status, bandwidth_mbps, latency_ms, utilization_percent) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                      (f"Link-{src}-{tgt}", src, tgt, "mpls_link", "active", 10000, random.uniform(1, 5), random.uniform(20, 70)))

    # Aggregation links
    for agg in agg_ids:
        c.execute("INSERT INTO links (name, source_id, target_id, type, status, bandwidth_mbps, latency_ms, utilization_percent) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                  (f"Link-{agg}-core", agg, core_ids[0], "mpls_link", "active", 5000, random.uniform(5, 15), random.uniform(30, 80)))

    conn.commit()

    # Predictions
    c.execute("INSERT INTO predictions (node_id, type, probability, confidence, eta_minutes, impact_score, impact_description) VALUES (?, ?, ?, ?, ?, ?, ?)",
              (node_map.get("R3-Bangalore-Core"), "device_failure", 0.94, 0.89, 34, 3, "3 sites, 21 branches"))
    c.execute("INSERT INTO predictions (node_id, type, probability, confidence, eta_minutes, impact_score, impact_description) VALUES (?, ?, ?, ?, ?, ?, ?)",
              (node_map.get("R6-Hyderabad-Aggregator"), "congestion", 0.78, 0.85, 120, 2, "Pune traffic affected"))

    conn.commit()

    # Threats
    c.execute("INSERT INTO threats (type, title, description, score, mitigation) VALUES (?, ?, ?, ?, ?)",
              ("route_hijacking", "Route Hijack Attempt", "AS 65001 advertising unauthorized prefixes", 85, "Investigate BGP neighbors"))
    c.execute("INSERT INTO threats (type, title, description, score, mitigation) VALUES (?, ?, ?, ?, ?)",
              ("abnormal_routing", "Abnormal Routing Pattern", "Unusual BGP updates from Router R7", 72, "Review BGP configuration"))
    c.execute("INSERT INTO threats (type, title, description, score, mitigation) VALUES (?, ?, ?, ?, ?)",
              ("config_drift", "Configuration Drift", "Router R12 config changed from baseline", 65, "Revert to baseline config"))

    conn.commit()

    # Incidents
    c.execute("INSERT INTO incidents (type, title, description, severity, root_cause, recommendation) VALUES (?, ?, ?, ?, ?, ?)",
              ("latency_spike", "Latency Spike Mumbai-Delhi", "Interface Gig0/2 saturated", "critical", "Traffic increase 217%", "Shift 34% traffic to backup"))
    c.execute("INSERT INTO incidents (type, title, description, severity, root_cause, recommendation) VALUES (?, ?, ?, ?, ?, ?)",
              ("link_degradation", "Link Degradation", "Optical signal below threshold", "warning", "Physical layer degradation", "Contact carrier"))

    conn.commit()

    # Recovery recommendations
    c.execute("INSERT INTO recovery_recommendations (action, description, confidence, expected_improvement, risk_level) VALUES (?, ?, ?, ?, ?)",
              ("Reroute Traffic", "Shift 34% traffic from R3 to backup path", 0.87, 67.0, "low"))
    c.execute("INSERT INTO recovery_recommendations (action, description, confidence, expected_improvement, risk_level) VALUES (?, ?, ?, ?, ?)",
              ("Activate Backup Link", "Enable MPLS-Backup-Path-Alpha", 0.92, 45.0, "low"))
    c.execute("INSERT INTO recovery_recommendations (action, description, confidence, expected_improvement, risk_level) VALUES (?, ?, ?, ?, ?)",
              ("Load Balancing", "Distribute traffic across parallel paths", 0.78, 52.0, "medium"))

    conn.commit()


# Initialize on import
init_db()


# ============= HELPER FUNCTIONS =============

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def jsonify(data):
    """Convert to JSON response"""
    return {"statusCode": 200, "body": json.dumps(data), "headers": {"Content-Type": "application/json"}}

def error_json(msg, status=500):
    return {"statusCode": status, "body": json.dumps({"error": msg})}


# ============= API ROUTES =============

def health(req):
    """Health check"""
    return jsonify({"status": "healthy", "timestamp": datetime.utcnow().isoformat()})


def network_topology(req):
    """Get network topology"""
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT * FROM nodes")
    nodes = [dict(row) for row in c.fetchall()]

    c.execute("SELECT * FROM links")
    links = [dict(row) for row in c.fetchall()]

    conn.close()

    # Add source/target names
    node_names = {n['id']: n['name'] for n in nodes}
    for link in links:
        link['source'] = {"id": link['source_id'], "name": node_names.get(link['source_id'])}
        link['target'] = {"id": link['target_id'], "name": node_names.get(link['target_id'])}

    return jsonify({"nodes": nodes, "links": links})


def dashboard_metrics(req):
    """Get dashboard metrics"""
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT COUNT(*) as total FROM nodes")
    total_nodes = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM nodes WHERE status = 'critical'")
    critical = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM nodes WHERE status = 'warning'")
    warning = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM links")
    total_links = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM predictions WHERE status = 'active'")
    active_preds = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM threats WHERE status = 'active'")
    active_threats = c.fetchone()[0]

    conn.close()

    # Calculate scores
    network_health = round(((total_nodes - critical) / total_nodes) * 100, 1) if total_nodes > 0 else 100
    risk_score = min(100, critical * 10 + warning * 5)
    availability = round(((total_nodes - 0) / total_nodes) * 100, 2) if total_nodes > 0 else 100

    return jsonify({
        "network_health_score": network_health,
        "risk_score": risk_score,
        "predicted_failures": critical,
        "active_threats": active_threats,
        "availability": availability,
        "sla_compliance": round(100 - risk_score * 0.3, 2),
        "total_nodes": total_nodes,
        "total_links": total_links,
        "critical_nodes": critical,
        "warning_nodes": warning
    })


def predictions_list(req):
    """Get all predictions"""
    conn = get_db()
    c = conn.cursor()

    c.execute("""
        SELECT p.*, n.name as node_name, n.location, n.status as node_status
        FROM predictions p
        LEFT JOIN nodes n ON p.node_id = n.id
        WHERE p.status = 'active'
    """)
    predictions = [dict(row) for row in c.fetchall()]

    conn.close()
    return jsonify(predictions)


def critical_predictions(req):
    """Get critical predictions"""
    conn = get_db()
    c = conn.cursor()

    c.execute("""
        SELECT p.id, p.node_id, n.name as node_name, p.type, p.probability, p.confidence, p.eta_minutes, p.impact_score, p.impact_description
        FROM predictions p
        LEFT JOIN nodes n ON p.node_id = n.id
        WHERE p.probability >= 0.7 AND p.status = 'active'
    """)
    predictions = [dict(row) for row in c.fetchall()]

    conn.close()
    return jsonify(predictions)


def threats_list(req):
    """Get active threats"""
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT * FROM threats WHERE status = 'active'")
    threats = [dict(row) for row in c.fetchall()]

    conn.close()
    return jsonify(threats)


def security_score(req):
    """Get security score"""
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT * FROM threats WHERE status = 'active'")
    threats = c.fetchall()

    if not threats:
        return jsonify({"score": 100.0, "risk_level": "low", "active_threats": 0})

    total_score = sum(t[3] for t in threats)  # score is column 3
    security_score = max(0, 100 - (total_score / len(threats)) * 0.1)

    risk_level = "low" if security_score >= 80 else "medium" if security_score >= 60 else "high" if security_score >= 40 else "critical"

    return jsonify({
        "score": round(security_score, 1),
        "risk_level": risk_level,
        "active_threats": len(threats)
    })


def incidents_list(req):
    """Get incidents"""
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT * FROM incidents ORDER BY created_at DESC")
    incidents = [dict(row) for row in c.fetchall()]

    conn.close()
    return jsonify(incidents)


def incident_analyze(req, incident_id):
    """Analyze incident"""
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT * FROM incidents WHERE id = ?", (incident_id,))
    incident = c.fetchone()

    if not incident:
        return error_json("Incident not found", 404)

    # Build analysis
    analysis = {
        "incident": {
            "id": incident[0],
            "title": incident[3],
            "type": incident[2],
            "severity": incident[5],
            "status": incident[6]
        },
        "root_cause": incident[7] or "Analysis in progress...",
        "reason": f"{incident[3]} - detailed analysis based on telemetry patterns",
        "impact": {
            "affected_node": "Multiple nodes",
            "location": "Regional",
            "services_affected": ["Voice", "VPN", "Data"],
            "business_impact": "High" if incident[5] == "critical" else "Medium"
        },
        "recommendation": incident[8] or "Monitor and escalate if necessary"
    }

    conn.close()
    return jsonify(analysis)


def recovery_recommendations(req):
    """Get prioritized recommendations"""
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT * FROM recovery_recommendations WHERE status = 'pending' ORDER BY confidence DESC")
    recs = c.fetchall()

    recommendations = []
    for i, rec in enumerate(recs):
        recommendations.append({
            "id": rec[0],
            "priority": i + 1,
            "action": rec[3],
            "description": rec[4],
            "confidence": rec[5],
            "expected_improvement": rec[6],
            "risk_level": rec[7]
        })

    conn.close()
    return jsonify(recommendations)


def copilot_chat(req):
    """AI Copilot chat"""
    import re

    body = json.loads(req.get("body", "{}"))
    message = body.get("message", "").lower()

    # Demo responses
    responses = {
        "what will fail next": "Based on current telemetry analysis, Router R3-Bangalore-Core has a 94% failure probability expected within 34 minutes. The primary indicators are sustained high CPU (92%), memory pressure (88%), and interface error rates increasing over the past 2 hours.",
        "why is latency increasing": "Analysis shows latency increase due to:\n1. Interface Gig0/2 on Router R7 is saturated at 94% utilization\n2. Traffic spike of 217% detected from Bangalore region\n3. MPLS link between Delhi-Pune showing congestion\n\nRecommendation: Shift 34% traffic to Backup MPLS Path",
        "which branch is most at risk": "The following branches are at highest risk:\n1. Pune-Branch-12 (Risk: 89%)\n2. Mumbai-Branch-08 (Risk: 78%)\n3. Delhi-Branch-15 (Risk: 72%)\n\nPrimary concerns: aging equipment, bandwidth saturation, and proximity to predicted link failures.",
        "show critical routers": "Critical routers requiring immediate attention:\n\n1. R3-Bangalore-Core (Status: CRITICAL)\n   - Failure probability: 94%\n   - Expected failure: 34 minutes\n   - Impact: 3 sites, 21 branches\n\n2. R7-Delhi-Edge (Status: WARNING)\n   - CPU: 92%\n   - Memory: 88%\n   - Congestion detected",
        "what happens if router r7 fails": "If Router R7 fails:\n\n• Impact Zone: Delhi region, 15 branch sites\n• Affected Services:\n  - 2,400 active voice calls\n  - 850 VPN connections\n\n• Automatic Failover: BGP would reroute via R8 in ~45 seconds\n• Estimated Recovery Time: 4-7 minutes\n• Business Impact: High (SLA breach likely)",
        "recommend optimal reroute": "Optimal reroute recommendations:\n\n1. For Mumbai-Delhi traffic:\n   - Current: R3→R7→R12\n   - Alternative: R3→R8→R15 (latency +12ms, but stable)\n   - Expected improvement: 67%\n\n2. For Bangalore-Pune traffic:\n   - Current: R12→R7→R9\n   - Alternative: R12→R10→R9 (bandwidth available)"
    }

    for key, response in responses.items():
        if key in message:
            return jsonify({
                "response": response,
                "suggestions": list(responses.keys())[:3],
                "actions": []
            })

    # Default response
    return jsonify({
        "response": f"I understand you asked about: '{body.get('message')}'. I can help with network analysis, failure prediction, security threats, and optimization recommendations.",
        "suggestions": ["What will fail next?", "Why is latency increasing?", "Show critical routers"],
        "actions": []
    })


def copilot_suggestions(req):
    """Get copilot suggestions"""
    return jsonify([
        "What will fail next?",
        "Why is latency increasing?",
        "Which branch is most at risk?",
        "Show critical routers.",
        "What happens if Router R7 fails?",
        "Recommend optimal reroute."
    ])


def simulation_run(req):
    """Run network simulation"""
    body = json.loads(req.get("body", "{}"))
    mode = body.get("mode", "+1h")
    scenario = body.get("scenario", "traffic_spike")

    scenarios = {
        "traffic_spike": {"description": "Simulate 200% traffic increase", "latency": "+150ms", "packet_loss": "+12%"},
        "router_failure": {"description": "Simulate complete router failure", "services": "All connected branches", "failover": "45 seconds"},
        "fiber_cut": {"description": "Simulate physical fiber cut", "link_down": "Primary MPLS", "recovery": "180 min"},
        "link_congestion": {"description": "Simulate link congestion at 95%", "latency": "+80ms", "packet_loss": "+5%"}
    }

    scenario_data = scenarios.get(scenario, scenarios["traffic_spike"])

    affected_sites = {
        "traffic_spike": ["Pune-Branch-12", "Mumbai-Branch-08", "Delhi-Branch-15"],
        "router_failure": ["All Delhi Region Sites"],
        "fiber_cut": ["Bangalore-DC2", "Chennai-Branch-05"],
        "link_congestion": ["Mumbai-Branch-01", "Mumbai-Branch-02"]
    }

    return jsonify({
        "mode": mode,
        "scenario": scenario,
        "predicted_impact": {
            "scenario": scenario,
            "description": scenario_data["description"],
            "time_ahead": mode,
            "predicted_effects": scenario_data,
            "severity": "high" if mode in ["+6h", "+24h"] else "medium"
        },
        "affected_sites": affected_sites.get(scenario, []),
        "recovery_time_minutes": {"traffic_spike": 15, "router_failure": 4.5, "fiber_cut": 180, "link_congestion": 30}.get(scenario, 60),
        "alternative_routes": [
            {"from": "R3-Mumbai", "to": "R8-Delhi", "path": "R3→R8→R15", "latency": "+12ms"},
            {"from": "R12-Bangalore", "to": "R9-Hyderabad", "path": "R12→R10→R9", "latency": "+8ms"}
        ]
    })


def simulation_scenarios(req):
    """Get available scenarios"""
    return jsonify([
        {"id": "traffic_spike", "description": "Simulate 200% traffic increase"},
        {"id": "router_failure", "description": "Simulate complete router failure"},
        {"id": "fiber_cut", "description": "Simulate physical fiber cut"},
        {"id": "link_congestion", "description": "Simulate link congestion at 95%"}
    ])


def simulation_time_modes(req):
    """Get available time modes"""
    return jsonify([
        {"id": "+15m", "minutes": 15},
        {"id": "+30m", "minutes": 30},
        {"id": "+1h", "minutes": 60},
        {"id": "+6h", "minutes": 360},
        {"id": "+24h", "minutes": 1440}
    ])


def generate_report(req):
    """Generate report"""
    body = json.loads(req.get("body", "{}"))
    report_type = body.get("report_type", "executive")

    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM nodes")
    total_nodes = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM predictions WHERE status = 'active'")
    active_preds = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM threats WHERE status = 'active'")
    active_threats = c.fetchone()[0]

    conn.close()

    reports = {
        "executive": {
            "network_overview": {"total_nodes": total_nodes, "network_health_score": 94, "critical_nodes": 1},
            "predictions": {"active_predictions": active_preds},
            "security": {"active_threats": active_threats, "risk_level": "medium"}
        },
        "incidents": {"total_incidents": 2, "by_severity": {"critical": 1, "warning": 1}},
        "compliance": {"compliance_status": {"sla_compliance": 98.5, "security_compliance": 95}},
        "daily_ops": {"daily_summary": {"network_status": "operational", "major_incidents": 0}}
    }

    return jsonify({
        "report_type": report_type,
        "generated_at": datetime.utcnow().isoformat(),
        "data": reports.get(report_type, {}),
        "summary": f"Report generated successfully. {total_nodes} nodes monitored."
    })


# ============= REQUEST ROUTER =============

def handler(req):
    """Main request handler"""
    path = req.get("path", "/")
    method = req.get("method", "GET")

    # Strip leading slash
    path = path.lstrip("/")

    # Route to handler
    if path == "health" or path == "":
        return health(req)
    elif path == "api/health":
        return health(req)
    elif path == "api/network/topology":
        return network_topology(req)
    elif path == "api/network/dashboard-metrics":
        return dashboard_metrics(req)
    elif path == "api/predictions":
        return predictions_list(req)
    elif path == "api/predictions/critical/list":
        return critical_predictions(req)
    elif path == "api/security/threats":
        return threats_list(req)
    elif path == "api/security/score":
        return security_score(req)
    elif path == "api/rca/incidents":
        return incidents_list(req)
    elif path.startswith("api/rca/analyze/"):
        incident_id = path.split("/")[-1]
        return incident_analyze(req, incident_id)
    elif path == "api/recovery/prioritized":
        return recovery_recommendations(req)
    elif path == "api/copilot/chat":
        return copilot_chat(req)
    elif path == "api/copilot/suggestions":
        return copilot_suggestions(req)
    elif path == "api/simulation/run":
        return simulation_run(req)
    elif path == "api/simulation/scenarios":
        return simulation_scenarios(req)
    elif path == "api/simulation/time-modes":
        return simulation_time_modes(req)
    elif path == "api/reports/generate":
        return generate_report(req)
    else:
        return error_json(f"Endpoint not found: {path}", 404)


# ============= VERCEL ENTRY POINT =============

def main(request):
    """Vercel entry point - handles the request"""
    # Convert Vercel request to our format
    req = {
        "path": request.url.path,
        "method": request.method,
        "headers": dict(request.headers),
        "body": request.body.decode() if request.body else "{}"
    }
    return handler(req)


# For local testing
if __name__ == "__main__":
    # Run a simple HTTP server for local testing
    from http.server import HTTPServer, BaseHTTPRequestHandler
    import urllib.parse

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()

            req = {
                "path": urllib.parse.urlparse(self.path).path,
                "method": "GET",
                "headers": {},
                "body": "{}"
            }
            response = handler(req)
            self.wfile.write(response.get("body", "{}").encode())

        def do_POST(self):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()

            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length).decode() if content_length > 0 else "{}"

            req = {
                "path": urllib.parse.urlparse(self.path).path,
                "method": "POST",
                "headers": {},
                "body": body
            }
            response = handler(req)
            self.wfile.write(response.get("body", "{}").encode())

    print("Starting MPLS Guardian AI API on http://localhost:8000")
    server = HTTPServer(("localhost", 8000), Handler)
    server.serve_forever()