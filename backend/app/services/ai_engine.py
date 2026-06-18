"""
AI Copilot Engine for MPLS Guardian AI
Provides intelligent responses based on network state and context
"""
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import Node, Link, Telemetry, Prediction, Threat, Incident, NodeStatus
from app.services.ml_engine import MLPredictionEngine
from datetime import datetime, timedelta
import random
import json


class AICopilotEngine:
    def __init__(self, db: Session):
        self.db = db
        self.ml_engine = MLPredictionEngine(db)

    def get_network_summary(self) -> str:
        """Get network summary"""
        total_nodes = self.db.query(Node).count()
        critical = self.db.query(Node).filter(Node.status == NodeStatus.CRITICAL).count()
        warning = self.db.query(Node).filter(Node.status == NodeStatus.WARNING).count()
        healthy = total_nodes - critical - warning

        total_links = self.db.query(Link).count()
        active_links = self.db.query(Link).filter(Link.status == "active").count()

        active_predictions = self.db.query(Prediction).filter(Prediction.status == "active").count()
        active_threats = self.db.query(Threat).filter(Threat.status == "active").count()

        return f"""Network Status Summary:
- Total Nodes: {total_nodes} (Healthy: {healthy}, Warning: {warning}, Critical: {critical})
- Total Links: {total_links} (Active: {active_links})
- Active Predictions: {active_predictions}
- Active Security Threats: {active_threats}"""

    def get_critical_nodes_info(self) -> list:
        """Get information about critical nodes"""
        critical_nodes = self.db.query(Node).filter(
            Node.status == NodeStatus.CRITICAL
        ).all()

        results = []
        for node in critical_nodes:
            health = self.ml_engine.analyze_node_health(node.id)
            results.append({
                "name": node.name,
                "location": node.location,
                "type": node.type.value,
                "health_score": health["health_score"],
                "concerns": health.get("concerns", [])
            })

        return results

    def get_predictions_summary(self) -> str:
        """Get summary of active predictions"""
        predictions = self.db.query(Prediction).filter(
            Prediction.status == "active"
        ).order_by(desc(Prediction.probability)).limit(5).all()

        if not predictions:
            return "No active predictions at this time."

        summary = "Active Predictions:\n"
        for i, pred in enumerate(predictions, 1):
            node = self.db.query(Node).filter(Node.id == pred.node_id).first()
            summary += f"{i}. {node.name if node else 'Unknown'}: {pred.type.value} "
            summary += f"- {(pred.probability * 100):.0f}% probability"
            if pred.eta_minutes:
                summary += f", ETA: {pred.eta_minutes:.0f} min"
            summary += "\n"

        return summary

    def get_threats_summary(self) -> str:
        """Get summary of active threats"""
        threats = self.db.query(Threat).filter(
            Threat.status == "active"
        ).all()

        if not threats:
            return "No active security threats."

        summary = f"Active Security Threats ({len(threats)}):\n"
        for threat in threats:
            summary += f"- {threat.title}: Score {threat.score:.0f}\n"

        return summary

    def analyze_latency_issues(self) -> str:
        """Analyze potential latency issues"""
        # Get nodes with high latency
        cutoff = datetime.utcnow() - timedelta(hours=1)
        high_latency = self.db.query(
            Telemetry.node_id,
            func.avg(Telemetry.value).label("avg_latency")
        ).filter(
            Telemetry.metric == "latency",
            Telemetry.timestamp >= cutoff
        ).group_by(Telemetry.node_id).all()

        issues = []
        for node_id, avg_lat in high_latency:
            if avg_lat and avg_lat > 50:
                node = self.db.query(Node).filter(Node.id == node_id).first()
                if node:
                    issues.append(f"- {node.name}: {avg_lat:.1f}ms average latency")

        if issues:
            return "Latency Issues Detected:\n" + "\n".join(issues) + "\n\nRecommendations:\n- Check for link congestion\n- Review traffic patterns\n- Consider traffic engineering"
        else:
            return "No significant latency issues detected. Network is performing within normal parameters."

    def get_most_at_risk_branches(self) -> str:
        """Get branches most at risk"""
        # Get branch nodes (sites)
        branches = self.db.query(Node).filter(Node.type == "site").all()

        risk_scores = []
        for branch in branches:
            # Get connected links
            links = self.db.query(Link).filter(
                (Link.source_id == branch.id) | (Link.target_id == branch.id)
            ).all()

            # Calculate risk based on connected link status and utilization
            risk = 0
            for link in links:
                if link.status == "degraded":
                    risk += 20
                elif link.status == "failed":
                    risk += 50
                if link.utilization_percent and link.utilization_percent > 80:
                    risk += 15
                elif link.utilization_percent and link.utilization_percent > 60:
                    risk += 5

            # Check node health
            health = self.ml_engine.analyze_node_health(branch.id)
            risk += (100 - health["health_score"]) * 0.3

            if risk > 30:
                risk_scores.append((branch.name, risk, branch.location))

        # Sort by risk
        risk_scores.sort(key=lambda x: x[1], reverse=True)
        top_risky = risk_scores[:5]

        if not top_risky:
            return "No branches are currently at high risk."

        summary = "Branches Most at Risk:\n"
        for name, risk, location in top_risky:
            summary += f"- {name} ({location}): Risk Score {risk:.0f}\n"

        return summary

    def analyze_router_failure_scenario(self, router_name: str) -> str:
        """Analyze impact of router failure"""
        router = self.db.query(Node).filter(Node.name.ilike(f"%{router_name}%")).first()

        if not router:
            return f"Router '{router_name}' not found in network."

        # Get connected links
        connected_links = self.db.query(Link).filter(
            (Link.source_id == router.id) | (Link.target_id == router.id)
        ).all()

        # Get affected nodes
        affected_nodes = set()
        for link in connected_links:
            if link.source_id == router.id:
                affected_nodes.add(link.target_id)
            else:
                affected_nodes.add(link.source_id)

        # Get branches connected through this router
        branches = self.db.query(Node).filter(
            Node.type == "site"
        ).all()

        downstream_branches = []
        for branch in branches:
            branch_links = self.db.query(Link).filter(
                (Link.source_id == branch.id) | (Link.target_id == branch.id)
            ).all()
            for link in branch_links:
                if link.source_id in affected_nodes or link.target_id in affected_nodes:
                    downstream_branches.append(branch.name)
                    break

        summary = f"""Impact Analysis for {router.name} Failure:
- Location: {router.location}
- Connected Links: {len(connected_links)}
- Directly Affected Nodes: {len(affected_nodes)}
- Downstream Branch Sites: {len(downstream_branches)}

Services Affected:
- Voice calls through affected branches
- VPN connections
- Data traffic

Estimated Recovery Time: 4-7 minutes (BGP failover)
Business Impact: {'High' if len(downstream_branches) > 10 else 'Medium'}

Recommendations:
- Enable traffic engineering backup paths
- Pre-position spare hardware
- Review failover procedures"""

        return summary

    def generate_reroute_recommendations(self) -> str:
        """Generate optimal reroute recommendations"""
        # Find congested links
        congested_links = self.db.query(Link).filter(
            Link.utilization_percent > 70
        ).all()

        if not congested_links:
            return "No congested links detected. Network is operating efficiently."

        recommendations = "Optimal Reroute Recommendations:\n"

        for link in congested_links:
            source = self.db.query(Node).filter(Node.id == link.source_id).first()
            target = self.db.query(Node).filter(Node.id == link.target_id).first()

            if source and target:
                # Find alternative paths
                alt_links = self.db.query(Link).filter(
                    Link.source_id == link.source_id,
                    Link.id != link.id,
                    Link.status == "active"
                ).all()

                recommendations += f"\n{link.name} ({link.utilization_percent:.0f}% utilized):\n"
                recommendations += f"  Current: {source.name} -> {target.name}\n"

                if alt_links:
                    alt = alt_links[0]
                    alt_target = self.db.query(Node).filter(Node.id == alt.target_id).first()
                    recommendations += f"  Alternative: {source.name} -> {alt_target.name if alt_target else 'N/A'}\n"
                    recommendations += f"  Expected improvement: {(100 - link.utilization_percent + 20):.0f}%\n"
                else:
                    recommendations += "  No direct alternative available\n"

        return recommendations

    def process_message(self, message: str) -> dict:
        """Process a user message and generate response"""
        msg_lower = message.lower()

        # Determine intent
        if any(kw in msg_lower for kw in ["what will fail", "predict", "failure", "fail next"]):
            response = self.get_predictions_summary()
            response += "\n\n" + self.get_critical_nodes_summary()

        elif any(kw in msg_lower for kw in ["latency", "slow", "latency increasing", "why is"]):
            response = self.analyze_latency_issues()

        elif any(kw in msg_lower for kw in ["branch", "risk", "at risk", "most at risk"]):
            response = self.get_most_at_risk_branches()

        elif any(kw in msg_lower for kw in ["critical", "status", "health", "network health"]):
            response = self.get_network_summary()
            response += "\n\n" + self.get_critical_nodes_summary()

        elif any(kw in msg_lower for kw in ["threat", "security", "attack", "hijack"]):
            response = self.get_threats_summary()

        elif any(kw in msg_lower for kw in ["router r7", "router fail", "if router", "fail scenario", "what happens if"]):
            # Extract router name from message
            import re
            router_match = re.search(r'router\s*r?\d+', msg_lower)
            router_name = router_match.group() if router_match else "R7"
            response = self.analyze_router_failure_scenario(router_name)

        elif any(kw in msg_lower for kw in ["reroute", "reroute", "optimal route", "recommend route"]):
            response = self.generate_reroute_recommendations()

        else:
            # Default response with network context
            response = self.get_network_summary()
            response += "\n\nI can help with:\n"
            response += "- 'What will fail next?' - Failure predictions\n"
            response += "- 'Why is latency increasing?' - Latency analysis\n"
            response += "- 'Which branch is most at risk?' - Risk assessment\n"
            response += "- 'Show critical routers' - Critical node status\n"
            response += "- 'What happens if Router R7 fails?' - Failure scenario\n"
            response += "- 'Recommend optimal reroute' - Traffic optimization\n"

        # Generate suggestions
        suggestions = [
            "What will fail next?",
            "Why is latency increasing?",
            "Which branch is most at risk?",
            "Recommend optimal reroute."
        ]

        # Generate actions based on network state
        actions = []

        # Check for critical nodes
        critical = self.get_critical_nodes_info()
        if critical:
            actions.append({
                "type": "investigate",
                "label": f"Investigate {len(critical)} critical nodes",
                "priority": "high"
            })

        # Check for threats
        threats = self.db.query(Threat).filter(Threat.status == "active").count()
        if threats > 0:
            actions.append({
                "type": "security",
                "label": f"Review {threats} active threats",
                "priority": "medium"
            })

        return {
            "response": response,
            "suggestions": suggestions,
            "actions": actions
        }

    def get_critical_nodes_summary(self) -> str:
        """Get summary of critical nodes"""
        critical = self.get_critical_nodes_info()

        if not critical:
            return "No critical nodes at this time."

        summary = "Critical Nodes Requiring Attention:\n"
        for node in critical:
            summary += f"- {node['name']} ({node['location']}): "
            summary += f"Health {node['health_score']:.0f}%\n"
            if node.get("concerns"):
                summary += f"  Concerns: {', '.join(node['concerns'])}\n"

        return summary


def get_ai_engine(db: Session):
    return AICopilotEngine(db)