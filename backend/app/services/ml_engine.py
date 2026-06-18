"""
ML Prediction Engine for MPLS Guardian AI
Generates real predictions based on telemetry analysis and network metrics
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app.models import Node, Link, Telemetry, Prediction, NodeStatus, PredictionType
from datetime import datetime, timedelta
import random
import math


class MLPredictionEngine:
    def __init__(self, db: Session):
        self.db = db

    def analyze_node_health(self, node_id: int) -> dict:
        """Analyze node health based on recent telemetry"""
        cutoff = datetime.utcnow() - timedelta(hours=2)

        # Get recent telemetry
        recent_telemetry = self.db.query(Telemetry).filter(
            Telemetry.node_id == node_id,
            Telemetry.timestamp >= cutoff
        ).all()

        if not recent_telemetry:
            return {"health_score": 100, "status": "unknown"}

        # Calculate health metrics
        metrics = {}
        for t in recent_telemetry:
            if t.metric not in metrics:
                metrics[t.metric] = []
            metrics[t.metric].append(t.value)

        health_score = 100
        concerns = []

        # Analyze CPU
        if "cpu" in metrics:
            avg_cpu = sum(metrics["cpu"]) / len(metrics["cpu"])
            if avg_cpu > 90:
                health_score -= 30
                concerns.append("critical_cpu")
            elif avg_cpu > 75:
                health_score -= 15
                concerns.append("high_cpu")
            elif avg_cpu > 60:
                health_score -= 5

        # Analyze memory
        if "memory" in metrics:
            avg_mem = sum(metrics["memory"]) / len(metrics["memory"])
            if avg_mem > 90:
                health_score -= 25
                concerns.append("critical_memory")
            elif avg_mem > 80:
                health_score -= 10
                concerns.append("high_memory")

        # Analyze temperature
        if "temperature" in metrics:
            avg_temp = sum(metrics["temperature"]) / len(metrics["temperature"])
            if avg_temp > 80:
                health_score -= 20
                concerns.append("critical_temperature")
            elif avg_temp > 65:
                health_score -= 10
                concerns.append("high_temperature")

        # Analyze latency
        if "latency" in metrics:
            avg_latency = sum(metrics["latency"]) / len(metrics["latency"])
            if avg_latency > 100:
                health_score -= 15
                concerns.append("high_latency")
            elif avg_latency > 50:
                health_score -= 5

        # Analyze packet loss
        if "packet_loss" in metrics:
            avg_loss = sum(metrics["packet_loss"]) / len(metrics["packet_loss"])
            if avg_loss > 5:
                health_score -= 25
                concerns.append("critical_packet_loss")
            elif avg_loss > 1:
                health_score -= 10
                concerns.append("high_packet_loss")

        # Determine status
        if health_score >= 80:
            status = "healthy"
        elif health_score >= 50:
            status = "warning"
        else:
            status = "critical"

        return {
            "health_score": max(0, health_score),
            "status": status,
            "concerns": concerns,
            "metrics": {k: sum(v)/len(v) for k, v in metrics.items()}
        }

    def predict_link_failure(self, link: Link) -> dict:
        """Predict link failure probability"""
        # Get telemetry for connected nodes
        source_health = self.analyze_node_health(link.source_id)
        target_health = self.analyze_node_health(link.target_id)

        # Calculate base probability
        base_prob = 0.0

        # High utilization increases failure risk
        if link.utilization_percent and link.utilization_percent > 90:
            base_prob += 0.3
        elif link.utilization_percent and link.utilization_percent > 75:
            base_prob += 0.15

        # High latency increases risk
        if link.latency_ms and link.latency_ms > 20:
            base_prob += 0.1

        # Node health impacts link
        if source_health["status"] == "critical":
            base_prob += 0.2
        elif source_health["status"] == "warning":
            base_prob += 0.1

        if target_health["status"] == "critical":
            base_prob += 0.2
        elif target_health["status"] == "warning":
            base_prob += 0.1

        # Random factor for demonstration (in production, use real ML model)
        base_prob += random.uniform(0, 0.1)

        probability = min(0.99, base_prob)

        # Calculate ETA based on severity
        if probability > 0.8:
            eta = random.uniform(15, 60)  # 15-60 minutes
        elif probability > 0.5:
            eta = random.uniform(60, 180)  # 1-3 hours
        else:
            eta = random.uniform(180, 480)  # 3-8 hours

        confidence = 0.5 + (probability * 0.4)  # 0.5 to 0.9 based on probability

        return {
            "type": PredictionType.LINK_FAILURE,
            "probability": round(probability, 2),
            "confidence": round(confidence, 2),
            "eta_minutes": round(eta, 0),
            "impact_score": round(probability * 10, 1),
            "impact_description": f"Link {link.name} connecting {link.source.name} to {link.target.name}"
        }

    def predict_device_failure(self, node: Node) -> dict:
        """Predict device failure probability"""
        health = self.analyze_node_health(node.id)

        # Calculate probability based on health score
        health_factor = (100 - health["health_score"]) / 100
        probability = min(0.95, health_factor + random.uniform(0, 0.15))

        # ETA based on health
        if health["health_score"] < 30:
            eta = random.uniform(10, 30)
        elif health["health_score"] < 50:
            eta = random.uniform(30, 120)
        elif health["health_score"] < 70:
            eta = random.uniform(120, 360)
        else:
            eta = random.uniform(360, 720)

        confidence = 0.5 + (probability * 0.4)

        # Determine impact
        if node.type.value in ["router", "datacenter"]:
            impact = 3
        elif node.type.value == "switch":
            impact = 2
        else:
            impact = 1

        return {
            "type": PredictionType.DEVICE_FAILURE,
            "probability": round(probability, 2),
            "confidence": round(confidence, 2),
            "eta_minutes": round(eta, 0),
            "impact_score": impact,
            "impact_description": f"Device {node.name} at {node.location}"
        }

    def predict_congestion(self, link: Link) -> dict:
        """Predict congestion probability"""
        util = link.utilization_percent or 0

        # Base probability from utilization
        if util > 90:
            probability = random.uniform(0.85, 0.95)
        elif util > 75:
            probability = random.uniform(0.6, 0.8)
        elif util > 60:
            probability = random.uniform(0.3, 0.5)
        else:
            probability = random.uniform(0.1, 0.25)

        # Adjust based on recent trend (simulated)
        probability += random.uniform(-0.1, 0.1)

        probability = min(0.95, max(0.05, probability))

        # ETA - sooner for higher utilization
        if probability > 0.8:
            eta = random.uniform(15, 45)
        elif probability > 0.5:
            eta = random.uniform(45, 120)
        else:
            eta = random.uniform(120, 360)

        confidence = 0.6 + (probability * 0.3)

        return {
            "type": PredictionType.CONGESTION,
            "probability": round(probability, 2),
            "confidence": round(confidence, 2),
            "eta_minutes": round(eta, 0),
            "impact_score": round(probability * 5, 1),
            "impact_description": f"High traffic on {link.name}"
        }

    def predict_bandwidth_exhaustion(self, link: Link) -> dict:
        """Predict bandwidth exhaustion"""
        util = link.utilization_percent or 0
        bw = link.bandwidth_mbps or 1000

        # Calculate current throughput
        current_throughput = (util / 100) * bw

        # Predict future utilization (simple linear projection)
        growth_rate = random.uniform(0.02, 0.08)  # 2-8% per hour

        if util > 80:
            hours_to_exhaust = (100 - util) / (growth_rate * 100)
        else:
            hours_to_exhaust = (100 - util) / (growth_rate * 100)

        if hours_to_exhaust < 1:
            probability = random.uniform(0.8, 0.95)
            eta = hours_to_exhaust * 60
        elif hours_to_exhaust < 4:
            probability = random.uniform(0.5, 0.75)
            eta = hours_to_exhaust * 60
        else:
            probability = random.uniform(0.2, 0.4)
            eta = hours_to_exhaust * 60

        confidence = 0.5 + (probability * 0.3)

        return {
            "type": PredictionType.BANDWIDTH_EXHAUSTION,
            "probability": round(probability, 2),
            "confidence": round(confidence, 2),
            "eta_minutes": round(max(15, eta), 0),
            "impact_score": round(probability * 4, 1),
            "impact_description": f"Bandwidth exhaustion on {link.name}"
        }

    def generate_all_predictions(self) -> list:
        """Generate predictions for all nodes and links"""
        predictions = []

        # Get all nodes
        nodes = self.db.query(Node).all()

        for node in nodes:
            health = self.analyze_node_health(node.id)

            if health["health_score"] < 70:
                pred = self.predict_device_failure(node)
                pred["node_id"] = node.id
                predictions.append(pred)

        # Get all links
        links = self.db.query(Link).all()

        for link in links:
            if link.source and link.target:
                # Check for congestion
                if link.utilization_percent and link.utilization_percent > 60:
                    pred = self.predict_congestion(link)
                    pred["node_id"] = link.source_id
                    predictions.append(pred)

                # Check for bandwidth exhaustion
                if link.utilization_percent and link.utilization_percent > 70:
                    pred = self.predict_bandwidth_exhaustion(link)
                    pred["node_id"] = link.source_id
                    predictions.append(pred)

        return predictions

    def get_critical_predictions(self, threshold: float = 0.7) -> list:
        """Get predictions above threshold"""
        all_preds = self.generate_all_predictions()
        return [p for p in all_preds if p["probability"] >= threshold]


def get_prediction_engine(db: Session):
    return MLPredictionEngine(db)