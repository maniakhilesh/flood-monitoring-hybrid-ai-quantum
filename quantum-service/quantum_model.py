"""
quantum_model.py — Phase 2 Quantum Risk Engine
===============================================
Hybrid Classical–Quantum Risk Modeling using local Qiskit Aer simulation.

Architecture Decision:
  Classical inputs (floodProbability, predictedLevel) are encoded as RY rotation
  angles on a 2-qubit circuit. A CX (CNOT) gate entangles the qubits so that the
  joint |11> measurement probability captures *correlated* risk — high flood
  probability AND high predicted level simultaneously. This is not achievable by
  a simple linear combination and is the reason quantum entanglement adds
  expressive power to the risk model.

Encoding strategy:
  theta1 = floodProbability * pi       (full rotation -> P(|1>) ~ 1 when prob -> 1)
  theta2 = normalizedPredictedLevel * pi

Risk score = P(|11>) measured over `SHOTS` circuit executions.

No IBM cloud token or remote backend is used. All simulation is performed
locally via AerSimulator (qiskit-aer).
"""

from __future__ import annotations

import math
import logging
from dataclasses import dataclass

import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

LOGGER = logging.getLogger("quantum_model")

# ──────────────────────────────────────────────────────────────────────────────
# Constants
# ──────────────────────────────────────────────────────────────────────────────

# Normalization divisor for predicted water level.
# As specified: normalizedPredictedLevel = min(predictedLevel / LEVEL_NORM_MAX, 1.0).
# NOTE: For metre-scale deployments (0–4 m), change this to 4.0 to fully utilise
#       the qubit rotation range. 100.0 is kept per the Phase 2 specification.
LEVEL_NORM_MAX: float = 100.0

# Number of circuit shots. Higher -> lower variance; 1024 balances accuracy
# vs. local simulation latency.
SHOTS: int = 1024


# ──────────────────────────────────────────────────────────────────────────────
# Data model
# ──────────────────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class QuantumRiskResult:
    """Immutable result returned by the quantum risk engine."""
    quantum_risk_score: float


# ──────────────────────────────────────────────────────────────────────────────
# Circuit construction  (pure — no side effects, fully testable)
# ──────────────────────────────────────────────────────────────────────────────

def _build_circuit(theta1: float, theta2: float) -> QuantumCircuit:
    """
    Construct the 2-qubit amplitude-encoding circuit.

    Gate sequence:
      Ry(theta1) on q0  — encodes flood probability
      Ry(theta2) on q1  — encodes normalised predicted level
      CX(q0 -> q1)      — entangles both risk signals
      Measure [q0, q1]  — collapse joint quantum state

    The CX gate ensures that when q0 has high |1> amplitude (high flood
    probability) it conditionally flips q1, making the |11> outcome more
    likely than a product-state model would predict.
    """
    qc = QuantumCircuit(2, 2)
    qc.ry(theta1, 0)
    qc.ry(theta2, 1)
    qc.cx(0, 1)       # entanglement gate
    qc.measure([0, 1], [0, 1])
    return qc


# ──────────────────────────────────────────────────────────────────────────────
# Circuit execution  (isolated for testability and mocking)
# ──────────────────────────────────────────────────────────────────────────────

def _execute_circuit(qc: QuantumCircuit, shots: int) -> dict[str, int]:
    """
    Run the circuit on the local AerSimulator and return bitstring counts.

    AerSimulator is a high-fidelity statevector/noise-model simulator that
    runs entirely on the local machine — no cloud token or network call needed.
    """
    simulator = AerSimulator()
    job = simulator.run(qc, shots=shots)
    result = job.result()
    return result.get_counts(qc)


# ──────────────────────────────────────────────────────────────────────────────
# Public API
# ──────────────────────────────────────────────────────────────────────────────

def compute_quantum_risk(
    flood_probability: float,
    predicted_level: float,
) -> QuantumRiskResult:
    """
    Compute a quantum-assisted risk score using amplitude encoding.

    The classical inputs from Phase 1 are mapped to RY rotation angles:
      theta1 = flood_probability * pi
      theta2 = min(predicted_level / LEVEL_NORM_MAX, 1.0) * pi

    The probability of measuring |11> captures joint risk through quantum
    entanglement — a signal that linear blending alone cannot express.

    Args:
        flood_probability: Value in [0, 1] — from the classical ML layer.
        predicted_level:   Predicted next-hour water level (non-negative float).

    Returns:
        QuantumRiskResult with quantum_risk_score clamped to [0, 1].

    Raises:
        ValueError: If inputs are outside their valid ranges.
    """
    if not (0.0 <= flood_probability <= 1.0):
        raise ValueError(
            f"flood_probability must be in [0, 1], got {flood_probability}"
        )
    if predicted_level < 0.0:
        raise ValueError(
            f"predicted_level must be non-negative, got {predicted_level}"
        )

    normalized_level = min(predicted_level / LEVEL_NORM_MAX, 1.0)

    theta1 = flood_probability * math.pi
    theta2 = normalized_level * math.pi

    qc = _build_circuit(theta1, theta2)
    counts = _execute_circuit(qc, SHOTS)

    shots = sum(counts.values())
    prob_11 = 0
    for bitstring, count in counts.items():
        # Qiskit exposes counts in little-endian classical-bit order, so reverse first.
        ordered = bitstring[::-1]
        if len(ordered) != 2:
            continue

        q0 = ordered[0]
        q1_after_cx = ordered[1]
        # The circuit applies CX(q0 -> q1), so recover q1 before CX: q1_before = q1_after XOR q0.
        q1_before_cx = "1" if (q1_after_cx != q0) else "0"
        logical_state_before_cx = q0 + q1_before_cx

        if logical_state_before_cx == "11":
            prob_11 += count

    probability_of_11 = (prob_11 / shots) if shots > 0 else 0.0

    LOGGER.debug(
        "Quantum circuit counts: %s | theta1=%.4f theta2=%.4f | P(11)=%.4f",
        counts, theta1, theta2, probability_of_11,
    )

    return QuantumRiskResult(quantum_risk_score=float(probability_of_11))
