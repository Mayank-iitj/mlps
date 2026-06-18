from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.database import init_db, SessionLocal
from app.routes import (
    network, telemetry, predictions,
    copilot, security, rca, recovery,
    simulation, reports
)
from app.services.synth_data import initialize_synthetic_data
from app.services.ml_engine import MLPredictionEngine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize database and generate data
    logger.info("Starting MPLS Guardian AI...")
    init_db()

    # Generate synthetic data
    db = SessionLocal()
    try:
        # Check if data exists
        from app.models import Node, Prediction
        node_count = db.query(Node).count()

        if node_count == 0:
            logger.info("Generating initial synthetic data...")
            initialize_synthetic_data(db)
        else:
            logger.info(f"Database already has {node_count} nodes")

        # Generate predictions using ML engine
        pred_count = db.query(Prediction).count()
        if pred_count == 0:
            logger.info("Generating ML predictions...")
            ml_engine = MLPredictionEngine(db)
            predictions = ml_engine.generate_all_predictions()

            for pred_data in predictions:
                pred = Prediction(
                    node_id=pred_data["node_id"],
                    type=pred_data["type"],
                    probability=pred_data["probability"],
                    confidence=pred_data["confidence"],
                    eta_minutes=pred_data["eta_minutes"],
                    impact_score=pred_data["impact_score"],
                    impact_description=pred_data["impact_description"],
                    status="active"
                )
                db.add(pred)
            db.commit()
            logger.info(f"Generated {len(predictions)} predictions")

    finally:
        db.close()

    yield

    # Shutdown
    logger.info("Shutting down MPLS Guardian AI...")


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-Powered Air-Gapped Predictive Copilot for Secure MPLS Operations",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(network.router)
app.include_router(telemetry.router)
app.include_router(predictions.router)
app.include_router(copilot.router)
app.include_router(security.router)
app.include_router(rca.router)
app.include_router(recovery.router)
app.include_router(simulation.router)
app.include_router(reports.router)


@app.get("/")
def root():
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )