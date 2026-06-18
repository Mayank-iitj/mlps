"""
Synthetic Data Generator for MPLS Guardian AI
Generates realistic Indian MPLS network topology with telemetry
"""
from sqlalchemy.orm import Session
from app.models import (
    Node, Link, Telemetry, Prediction, Incident, Threat,
    RecoveryRecommendation, NodeType, NodeStatus, LinkType, LinkStatus,
    PredictionType, ThreatType, IncidentSeverity
)
from datetime import datetime, timedelta
import random
import json


# Indian cities for network topology
INDIAN_CITIES = {
    "Mumbai": {"lat": 19.0760, "lon": 72.8777, "region": "West"},
    "Delhi": {"lat": 28.6139, "lon": 77.2090, "region": "North"},
    "Bangalore": {"lat": 12.9716, "lon": 77.5946, "region": "South"},
    "Chennai": {"lat": 13.0827, "lon": 80.2707, "region": "South"},
    "Kolkata": {"lat": 22.5726, "lon": 88.3639, "region": "East"},
    "Hyderabad": {"lat": 17.3850, "lon": 78.4867, "region": "South"},
    "Pune": {"lat": 18.5204, "lon": 73.8567, "region": "West"},
    "Ahmedabad": {"lat": 23.0225, "lon": 72.5714, "region": "West"},
    "Jaipur": {"lat": 26.9124, "lon": 75.7873, "region": "North"},
    "Lucknow": {"lat": 26.8467, "lon": 80.9462, "region": "North"},
    "Chandigarh": {"lat": 30.7333, "lon": 76.7794, "region": "North"},
    "Kochi": {"lat": 9.9312, "lon": 76.2673, "region": "South"},
    "Indore": {"lat": 22.7196, "lon": 75.8577, "region": "West"},
    "Bhopal": {"lat": 23.2599, "lon": 77.4126, "region": "Central"},
    "Nagpur": {"lat": 21.1458, "lon": 79.0822, "region": "Central"},
    "Patna": {"lat": 25.5941, "lon": 85.1376, "region": "East"},
    "Guwahati": {"lat": 26.1445, "lon": 91.7362, "region": "East"},
    "Vijayawada": {"lat": 16.5062, "lon": 80.6480, "region": "South"},
    "Mysore": {"lat": 12.2958, "lon": 76.6394, "region": "South"},
    "Coimbatore": {"lat": 11.0168, "lon": 76.9558, "region": "South"}
}


def generate_network_topology(db: Session):
    """Generate Indian MPLS network topology"""

    # Clear existing data
    db.query(Link).delete()
    db.query(Telemetry).delete()
    db.query(Prediction).delete()
    db.query(Incident).delete()
    db.query(Threat).delete()
    db.query(RecoveryRecommendation).delete()
    db.query(Node).delete()
    db.commit()

    nodes = []
    node_map = {}

    # Create Core Routers (5)
    core_routers = [
        ("R1-Mumbai-Core", "Mumbai", "10.0.1.1"),
        ("R2-Delhi-Core", "Delhi", "10.0.2.1"),
        ("R3-Bangalore-Core", "Bangalore", "10.0.3.1"),
        ("R4-Chennai-Core", "Chennai", "10.0.4.1"),
        ("R5-Kolkata-Core", "Kolkata", "10.0.5.1")
    ]

    for name, city, ip in core_routers:
        node = Node(
            name=name,
            type=NodeType.ROUTER,
            status=NodeStatus.HEALTHY if random.random() > 0.1 else NodeStatus.WARNING,
            location=city,
            region=INDIAN_CITIES[city]["region"],
            ip_address=ip,
            metadata={"role": "core", "vendor": "Cisco", "model": "ASR 9000"}
        )
        db.add(node)
        nodes.append(node)

    # Create Aggregation Routers (8)
    agg_cities = ["Hyderabad", "Pune", "Ahmedabad", "Jaipur", "Lucknow", "Chandigarh", "Kochi", "Indore"]
    for i, city in enumerate(agg_cities):
        status = NodeStatus.CRITICAL if i == 0 and random.random() > 0.5 else NodeStatus.HEALTHY
        node = Node(
            name=f"R{6+i}-{city}-Aggregator",
            type=NodeType.ROUTER,
            status=status,
            location=city,
            region=INDIAN_CITIES[city]["region"],
            ip_address=f"10.0.{10+i}.1",
            metadata={"role": "aggregation", "vendor": "Juniper", "model": "MX 204"}
        )
        db.add(node)
        nodes.append(node)

    # Create Datacenters (2)
    dc1 = Node(
        name="DC1-Mumbai",
        type=NodeType.DATACENTER,
        status=NodeStatus.HEALTHY,
        location="Mumbai",
        region="West",
        ip_address="10.100.1.1",
        metadata={"role": "primary", "capacity_tb": 500}
    )
    db.add(dc1)
    nodes.append(dc1)

    dc2 = Node(
        name="DC2-Bangalore",
        type=NodeType.DATACENTER,
        status=NodeStatus.HEALTHY,
        location="Bangalore",
        region="South",
        ip_address="10.100.2.1",
        metadata={"role": "secondary", "capacity_tb": 500}
    )
    db.add(dc2)
    nodes.append(dc2)

    # Create Branch sites (50)
    branch_names = [
        "Pune-Branch-12", "Mumbai-Branch-08", "Delhi-Branch-15", "Bangalore-Branch-03",
        "Chennai-Branch-07", "Kolkata-Branch-04", "Hyderabad-Branch-11", "Ahmedabad-Branch-06",
        "Jaipur-Branch-09", "Lucknow-Branch-14", "Chandigarh-Branch-02", "Kochi-Branch-05",
        "Indore-Branch-10", "Bhopal-Branch-13", "Nagpur-Branch-16", "Patna-Branch-18",
        "Guwahati-Branch-19", "Vijayawada-Branch-20", "Mysore-Branch-21", "Coimbatore-Branch-22",
        "Surat-Branch-23", "Vadodara-Branch-24", "Ludhiana-Branch-25", "Agra-Branch-26",
        "Madurai-Branch-27", "Trivandrum-Branch-28", "Ranchi-Branch-29", "Bhubaneswar-Branch-30",
        "Cuttack-Branch-31", "Puducherry-Branch-32", "Tiruchirappalli-Branch-33", "Salem-Branch-34",
        "Tirunelveli-Branch-35", "Thoothukudi-Branch-36", "Nellai-Branch-37", "Erode-Branch-38",
        "Tiruppur-Branch-39", "Dindigul-Branch-40", "Thanjavur-Branch-41", "Nagapattinam-Branch-42",
        "Kumbakonam-Branch-43", "Karur-Branch-44", "Sivaganga-Branch-45", "Virudhunagar-Branch-46",
        "Ramanathapuram-Branch-47", "Theni-Branch-48", "Dharmapuri-Branch-49", "Krishnagiri-Branch-50",
        "Namakkal-Branch-51", "Perambalur-Branch-52"
    ]

    for name in branch_names[:50]:
        city = name.split("-")[0]
        if city in INDIAN_CITIES:
            status = random.choice([NodeStatus.HEALTHY, NodeStatus.HEALTHY, NodeStatus.HEALTHY, NodeStatus.WARNING])
            node = Node(
                name=name,
                type=NodeType.SITE,
                status=status,
                location=city,
                region=INDIAN_CITIES[city]["region"],
                ip_address=f"10.1.{random.randint(1, 255)}.1",
                metadata={"role": "branch", "employees": random.randint(50, 500)}
            )
            db.add(node)
            nodes.append(node)

    db.commit()

    # Reload nodes
    nodes = db.query(Node).all()
    for node in nodes:
        node_map[node.name] = node.id

    # Create Links
    links = []

    # Core mesh (fully connected)
    core_nodes = [n for n in nodes if "Core" in n.name]
    for i, src in enumerate(core_nodes):
        for tgt in core_nodes[i+1:]:
            link = Link(
                name=f"{src.name}-to-{tgt.name}",
                source_id=src.id,
                target_id=tgt.id,
                type=LinkType.MPLS_LINK,
                status=LinkStatus.ACTIVE,
                bandwidth_mbps=random.choice([10000, 10000, 10000, 5000]),
                latency_ms=random.uniform(1, 5),
                utilization_percent=random.uniform(20, 70)
            )
            db.add(link)
            links.append(link)

    # Core to Aggregation
    agg_nodes = [n for n in nodes if "Aggregator" in n.name]
    for agg in agg_nodes:
        # Connect to nearest core
        core = core_nodes[0]  # Mumbai
        link = Link(
            name=f"{agg.name}-to-{core.name}",
            source_id=agg.id,
            target_id=core.id,
            type=LinkType.MPLS_LINK,
            status=LinkStatus.ACTIVE,
            bandwidth_mbps=random.choice([5000, 2500, 1000]),
            latency_ms=random.uniform(5, 15),
            utilization_percent=random.uniform(30, 80)
        )
        db.add(link)
        links.append(link)

    # Datacenter links
    dc_nodes = [n for n in nodes if "DC" in n.name]
    for dc in dc_nodes:
        core = core_nodes[0] if "Mumbai" in dc.name else core_nodes[2]
        link = Link(
            name=f"{dc.name}-to-{core.name}",
            source_id=dc.id,
            target_id=core.id,
            type=LinkType.MPLS_LINK,
            status=LinkStatus.ACTIVE,
            bandwidth_mbps=40000,
            latency_ms=2,
            utilization_percent=random.uniform(40, 60)
        )
        db.add(link)
        links.append(link)

    # Branch to Aggregation/Aggregator to Core
    branch_nodes = [n for n in nodes if "Branch" in n.name]
    for branch in branch_nodes:
        # Find nearest aggregation router
        agg = random.choice(agg_nodes)
        link = Link(
            name=f"{branch.name}-to-{agg.name}",
            source_id=branch.id,
            target_id=agg.id,
            type=LinkType.MPLS_LINK,
            status=LinkStatus.ACTIVE,
            bandwidth_mbps=random.choice([1000, 500, 200, 100]),
            latency_ms=random.uniform(10, 30),
            utilization_percent=random.uniform(20, 90)
        )
        db.add(link)
        links.append(link)

    db.commit()
    print(f"Generated {len(nodes)} nodes and {len(links)} links")

    return nodes, links


def generate_telemetry(db: Session, hours: int = 24):
    """Generate synthetic telemetry data"""

    nodes = db.query(Node).all()
    metrics = [
        ("cpu", "percent"),
        ("memory", "percent"),
        ("temperature", "celsius"),
        ("latency", "ms"),
        ("packet_loss", "percent"),
        ("bandwidth", "mbps")
    ]

    now = datetime.utcnow()
    cutoff = now - timedelta(hours=hours)

    for node in nodes:
        # Generate telemetry for each metric
        current_time = cutoff

        while current_time <= now:
            for metric, unit in metrics:
                # Base values with some variation
                base_values = {
                    "cpu": random.uniform(20, 60),
                    "memory": random.uniform(30, 70),
                    "temperature": random.uniform(35, 55),
                    "latency": random.uniform(5, 25),
                    "packet_loss": random.uniform(0, 2),
                    "bandwidth": random.uniform(100, 800)
                }

                value = base_values.get(metric, 50)

                # Add some anomalies
                if node.status == NodeStatus.CRITICAL:
                    value *= random.uniform(1.5, 2.0)
                elif node.status == NodeStatus.WARNING:
                    value *= random.uniform(1.1, 1.3)

                telemetry = Telemetry(
                    node_id=node.id,
                    metric=metric,
                    value=round(value, 2),
                    unit=unit,
                    timestamp=current_time
                )
                db.add(telemetry)

            # Next sample (every 5 minutes)
            current_time += timedelta(minutes=5)

    db.commit()
    print(f"Generated telemetry data for {hours} hours")


def generate_predictions(db: Session):
    """Generate synthetic predictions"""

    nodes = db.query(Node).all()

    predictions_data = [
        ("R3-Bangalore-Core", PredictionType.DEVICE_FAILURE, 0.94, 0.89, 34, 3, "3 sites, 21 branches"),
        ("Link-R2-R6", PredictionType.CONGESTION, 0.78, 0.85, 120, 2, "Pune traffic affected"),
        ("R7-Hyderabad-Aggregator", PredictionType.ROUTE_INSTABILITY, 0.65, 0.72, 180, 1, "Route flapping detected"),
        ("Link-R1-R2", PredictionType.BANDWIDTH_EXHAUSTION, 0.72, 0.80, 60, 2, "Delhi-Mumbai traffic"),
    ]

    for node_name, ptype, prob, conf, eta, impact, desc in predictions_data:
        node = next((n for n in nodes if n.name == node_name), None)
        if node:
            # Update node status
            if prob > 0.8:
                node.status = NodeStatus.CRITICAL
            elif prob > 0.6:
                node.status = NodeStatus.WARNING

            prediction = Prediction(
                node_id=node.id,
                type=ptype,
                probability=prob,
                confidence=conf,
                eta_minutes=eta,
                impact_score=impact,
                impact_description=desc,
                status="active"
            )
            db.add(prediction)

    db.commit()
    print("Generated predictions")


def generate_threats(db: Session):
    """Generate synthetic security threats"""

    threats_data = [
        (ThreatType.ROUTE_HIJACKING, "Route Hijack Attempt Detected", 85, "AS 65001 advertising unauthorized prefixes"),
        (ThreatType.ABNORMAL_ROUTING, "Abnormal Routing Pattern", 72, "Unusual BGP updates from Router R7"),
        (ThreatType.CONFIG_DRIFT, "Configuration Drift Detected", 65, "Router R12 config changed from baseline"),
    ]

    for ttype, title, score, desc in threats_data:
        threat = Threat(
            type=ttype,
            title=title,
            description=desc,
            score=score,
            status="active",
            mitigation=f"Investigate {title} - review BGP neighbors and configuration"
        )
        db.add(threat)

    db.commit()
    print("Generated threats")


def generate_incidents(db: Session):
    """Generate synthetic incidents"""

    incidents_data = [
        ("latency_spike", "Latency Spike Mumbai-Delhi", "Critical", "Interface Gig0/2 saturated - traffic increase 217%"),
        ("link_degradation", "Link Degradation Detected", "Warning", "Optical signal strength below threshold"),
        ("route_flap", "BGP Route Flapping", "Warning", "47 flaps/minute on R12-Bangalore"),
    ]

    nodes = db.query(Node).all()
    node_map = {n.name: n.id for n in nodes}

    for itype, title, severity, desc in incidents_data:
        node_id = node_map.get("R3-Bangalore-Core", nodes[0].id) if "Bangalore" in title else None

        incident = Incident(
            node_id=node_id,
            type=itype,
            title=title,
            description=desc,
            severity=IncidentSeverity[severity.upper()],
            status="open",
            root_cause=desc,
            recommendation=f"Monitor and address {title}"
        )
        db.add(incident)

    db.commit()
    print("Generated incidents")


def generate_recommendations(db: Session):
    """Generate synthetic recovery recommendations"""

    recommendations_data = [
        (1, "Reroute Traffic", "Shift 34% traffic from R3-Mumbai to backup path", 0.87, 67.0, "low"),
        (2, "Activate Backup Link", "Enable MPLS-Backup-Path-Alpha for redundancy", 0.92, 45.0, "low"),
        (3, "Load Balancing", "Distribute traffic across parallel paths", 0.78, 52.0, "medium"),
    ]

    for inc_id, action, desc, conf, imp, risk in recommendations_data:
        rec = RecoveryRecommendation(
            incident_id=inc_id,
            action=action,
            description=desc,
            confidence=conf,
            expected_improvement=imp,
            risk_level=risk,
            status="pending"
        )
        db.add(rec)

    db.commit()
    print("Generated recommendations")


def initialize_synthetic_data(db: Session):
    """Initialize all synthetic data"""
    print("Generating synthetic data...")

    nodes, links = generate_network_topology(db)
    generate_telemetry(db, hours=24)
    generate_predictions(db)
    generate_threats(db)
    generate_incidents(db)
    generate_recommendations(db)

    print("Synthetic data generation complete!")
    return {"nodes": len(nodes), "links": len(links)}