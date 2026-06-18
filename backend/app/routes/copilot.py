from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Node, Prediction, Threat, Incident, Telemetry
from app.schemas import CopilotMessage, CopilotResponse
import httpx
import json
import random

router = APIRouter(prefix="/api/copilot", tags=["Copilot"])

# Demo responses for when no API key
DEMO_RESPONSES = {
    "what will fail next": "Based on current telemetry analysis, Router R3-Mumbai-Core has a 94% failure probability expected within 34 minutes. The primary indicators are sustained high CPU (92%), memory pressure (88%), and interface error rates increasing over the past 2 hours.",
    "why is latency increasing": "Analysis shows latency increase due to:\n1. Interface Gig0/2 on Router R7 is saturated at 94% utilization\n2. Traffic spike of 217% detected from Bangalore region\n3. MPLS link between Delhi-Pune showing congestion\n\nRecommendation: Shift 34% traffic to Backup MPLS Path",
    "which branch is most at risk": "The following branches are at highest risk:\n1. Pune-Branch-12 (Risk: 89%)\n2. Mumbai-Branch-08 (Risk: 78%)\n3. Delhi-Branch-15 (Risk: 72%)\n\nPrimary concerns: aging equipment, bandwidth saturation, and proximity to predicted link failures.",
    "show critical routers": "Critical routers requiring immediate attention:\n\n1. R3-Mumbai-Core (Status: CRITICAL)\n   - Failure probability: 94%\n   - Expected failure: 34 minutes\n   - Impact: 3 sites, 21 branches\n\n2. R7-Delhi-Edge (Status: WARNING)\n   - CPU: 92%\n   - Memory: 88%\n   - Congestion detected\n\n3. R12-Bangalore-Aggregator (Status: WARNING)\n   - Route flaps: 47/minute\n   - Config drift detected",
    "what happens if router r7 fails": "If Router R7 fails:\n\n• Impact Zone: Delhi region, 15 branch sites\n• Affected Services:\n  - 2,400 active voice calls\n  - 850 VPN connections\n  - 12 MB/s critical data traffic\n\n• Automatic Failover: BGP would reroute via R8 in ~45 seconds\n• Estimated Recovery Time: 4-7 minutes\n• Business Impact: High (SLA breach likely)\n\nRecommended Action: Enable traffic engineering backup paths immediately.",
    "recommend optimal reroute": "Optimal reroute recommendations:\n\n1. For Mumbai-Delhi traffic:\n   - Current: R3→R7→R12\n   - Alternative: R3→R8→R15 (latency +12ms, but stable)\n   - Expected improvement: 67%\n\n2. For Bangalore-Pune traffic:\n   - Current: R12→R7→R9\n   - Alternative: R12→R10→R9 (bandwidth available)\n   - Expected improvement: 45%\n\n3. Emergency backup for R3 failure:\n   - Activate: MPLS-Backup-Path-Alpha\n   - Capacity: 85% of primary\n   - Setup time: < 30 seconds"
}

SUGGESTED_PROMPTS = [
    "What will fail next?",
    "Why is latency increasing?",
    "Which branch is most at risk?",
    "Show critical routers.",
    "What happens if Router R7 fails?",
    "Recommend optimal reroute."
]


def get_network_context(db: Session) -> dict:
    """Get current network state for context"""
    nodes = db.query(Node).all()
    predictions = db.query(Prediction).filter(Prediction.status == "active").all()
    threats = db.query(Threat).filter(Threat.status == "active").all()

    return {
        "total_nodes": len(nodes),
        "critical_nodes": len([n for n in nodes if n.status.value == "critical"]),
        "active_predictions": len(predictions),
        "active_threats": len(threats)
    }


@router.post("/chat", response_model=CopilotResponse)
async def chat_with_copilot(message: CopilotMessage, db: Session = Depends(get_db)):
    msg_lower = message.message.lower()

    # Check for demo responses first
    for key, response in DEMO_RESPONSES.items():
        if key in msg_lower:
            return CopilotResponse(
                response=response,
                suggestions=SUGGESTED_PROMPTS,
                actions=[]
            )

    # Try cloud AI if API key available
    # For now, provide contextual response based on network state
    context = get_network_context(db)

    response_text = f"I understand you asked about: '{message.message}'. "

    if "status" in msg_lower or "health" in msg_lower:
        response_text += f"Current network health: {context['total_nodes']} nodes total, {context['critical_nodes']} in critical state. There are {context['active_predictions']} active failure predictions."

    elif "threat" in msg_lower or "security" in msg_lower:
        response_text += f"Active security threats: {context['active_threats']}. Current security posture shows elevated risk. Would you like detailed threat analysis?"

    elif "predict" in msg_lower or "fail" in msg_lower:
        response_text += f"There are {context['active_predictions']} active failure predictions. The most critical is Router R3-Mumbai with 94% failure probability."

    else:
        response_text += "I can help with network analysis, failure prediction, security threats, and optimization recommendations. Try asking:\n"
        response_text += "- 'What will fail next?'\n"
        response_text += "- 'Why is latency increasing?'\n"
        response_text += "- 'Show critical routers'\n"
        response_text += "- 'Recommend optimal reroute'"

    return CopilotResponse(
        response=response_text,
        suggestions=SUGGESTED_PROMPTS,
        actions=[]
    )


@router.get("/suggestions")
def get_suggestions():
    return SUGGESTED_PROMPTS