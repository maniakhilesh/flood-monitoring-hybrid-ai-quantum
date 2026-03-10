"""
main.py — Phase 2 Quantum Risk Microservice
============================================
FastAPI application exposing a single POST /quantum-risk endpoint.

This service accepts classical ML outputs (floodProbability, predictedLevel)
from the Java QuantumPredictionClient, runs a local 2-qubit Qiskit Aer circuit,
and returns a quantumRiskScore in [0, 1].

Run:
    uvicorn main:app --host 0.0.0.0 --port 8100
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from quantum_model import compute_quantum_risk


logging.basicConfig(level=logging.INFO)
LOGGER = logging.getLogger("quantum_service")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Log startup/shutdown; quantum_model is stateless so no warm-up needed."""
    LOGGER.info("Quantum service starting up — importing qiskit-aer backend...")
    # Trigger the qiskit-aer import now so the first real request is fast.
    try:
        from qiskit_aer import AerSimulator  # noqa: F401
        LOGGER.info("Quantum service ready. Backend: aer_simulator")
    except Exception as exc:
        LOGGER.error("qiskit-aer import failed: %s", exc)
    yield
    LOGGER.info("Quantum service shutting down.")


app = FastAPI(
    title="Hybrid Quantum Risk Microservice",
    description=(
        "Phase 2 local Qiskit Aer quantum risk engine. "
        "Encodes classical ML outputs as qubit rotation angles and returns "
        "P(|11>) as quantumRiskScore."
    ),
    version="2.0.0",
    lifespan=lifespan,
)


# ──────────────────────────────────────────────────────────────────────────────
# Request / Response models
# ──────────────────────────────────────────────────────────────────────────────

class QuantumRiskRequest(BaseModel):
    floodProbability: float = Field(
        ..., ge=0.0, le=1.0,
        description="Flood probability in [0, 1] — output of the classical ML service.",
    )
    predictedLevel: float = Field(
        ..., ge=0.0,
        description="Predicted next-hour water level in metres (non-negative).",
    )


class QuantumRiskResponse(BaseModel):
    quantumRiskScore: float = Field(
        ..., description="Quantum circuit risk score in [0, 1] — P(|11>) over 1024 shots.",
    )


# ──────────────────────────────────────────────────────────────────────────────
# Endpoint
# ──────────────────────────────────────────────────────────────────────────────

@app.get("/health")
def health() -> dict:
    """Readiness probe — confirms service is up and which simulator backend is active."""
    return {"status": "ok", "backend": "aer_simulator"}


@app.post("/quantum-risk", response_model=QuantumRiskResponse)
def compute_risk(request: QuantumRiskRequest) -> QuantumRiskResponse:
    """
    Compute a quantum-assisted risk score.

    Internally:
      - Maps floodProbability -> theta1 = p * pi  (RY angle on qubit 0)
      - Maps predictedLevel   -> theta2 = min(level/100, 1) * pi  (RY on qubit 1)
      - Applies CX entanglement gate
      - Returns P(|11>) measured over 1024 AerSimulator shots
    """
    LOGGER.info(
        "Quantum risk requested: floodProbability=%.4f predictedLevel=%.4f",
        request.floodProbability,
        request.predictedLevel,
    )

    try:
        result = compute_quantum_risk(
            flood_probability=request.floodProbability,
            predicted_level=request.predictedLevel,
        )
        LOGGER.info("Quantum risk score: %.4f", result.quantum_risk_score)
        return QuantumRiskResponse(quantumRiskScore=result.quantum_risk_score)

    except ValueError as exc:
        LOGGER.warning("Validation error in quantum risk input: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except Exception as exc:
        LOGGER.exception("Quantum circuit execution failed.")
        raise HTTPException(
            status_code=500, detail="Quantum simulation engine failure."
        ) from exc
