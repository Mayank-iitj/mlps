from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Node, Prediction, Threat, Incident, Telemetry
from app.schemas import CopilotMessage, CopilotResponse
from app.services.ai_engine import AICopilotEngine

router = APIRouter(prefix="/api/copilot", tags=["Copilot"])

SUGGESTED_PROMPTS = [
    "What will fail next?",
    "Why is latency increasing?",
    "Which branch is most at risk?",
    "Show critical routers.",
    "What happens if Router R7 fails?",
    "Recommend optimal reroute."
]


@router.post("/chat", response_model=CopilotResponse)
async def chat_with_copilot(message: CopilotMessage, db: Session = Depends(get_db)):
    """Process user message with AI engine"""
    ai_engine = AICopilotEngine(db)
    result = ai_engine.process_message(message.message)

    return CopilotResponse(
        response=result["response"],
        suggestions=result.get("suggestions", SUGGESTED_PROMPTS),
        actions=result.get("actions", [])
    )


@router.get("/suggestions")
def get_suggestions():
    return SUGGESTED_PROMPTS


@router.get("/network-context")
def get_network_context(db: Session = Depends(get_db)):
    """Get current network state for context"""
    ai_engine = AICopilotEngine(db)
    return {
        "summary": ai_engine.get_network_summary(),
        "critical_nodes": ai_engine.get_critical_nodes_info()
    }