from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from model import ClassicalFloodModel, predict, train


logging.basicConfig(level=logging.INFO)
LOGGER = logging.getLogger("ml_service")

model_instance: ClassicalFloodModel | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load the ML model on startup; clean up on shutdown."""
    global model_instance
    LOGGER.info("ML service starting up...")
    try:
        model_instance = train()
        LOGGER.info("Classical flood model trained and ready.")
    except Exception as exc:
        # Training failure must NOT crash the container — /health will report
        # model_loaded=false so callers know the model is unavailable.
        LOGGER.error("Model training failed — running in degraded mode: %s", exc)
        model_instance = None
    yield
    LOGGER.info("ML service shutting down.")


app = FastAPI(
    title="Classical Flood Prediction Service",
    description="Phase 1 AI microservice for flood probability and next-hour level prediction.",
    version="1.0.0",
    lifespan=lifespan,
)


class PredictionRequest(BaseModel):
    waterLevel: float = Field(..., ge=0.0, description="Current water level in meters")
    rateOfChange: float = Field(..., description="Recent level delta per sensor cycle")


class PredictionResponse(BaseModel):
    floodProbability: float
    predictedLevel: float


@app.get("/health")
def health() -> dict:
    """Readiness probe — confirms service is up and model is loaded."""
    return {"status": "ok", "model_loaded": model_instance is not None}


@app.post("/predict", response_model=PredictionResponse)
def predict_flood_risk(request: PredictionRequest) -> PredictionResponse:
    if model_instance is None:
        LOGGER.error("Prediction requested before model startup completed.")
        raise HTTPException(status_code=503, detail="Model is not ready.")

    try:
        result = predict(model_instance, request.waterLevel, request.rateOfChange)
        return PredictionResponse(
            floodProbability=result.flood_probability,
            predictedLevel=result.predicted_level,
        )
    except ValueError as exc:
        LOGGER.warning("Validation error in prediction input: %s", exc)
        raise HTTPException(status_code=400, detail="Invalid prediction input.") from exc
    except Exception as exc:
        LOGGER.exception("Prediction failed due to internal error.")
        raise HTTPException(status_code=500, detail="Prediction engine failure.") from exc
