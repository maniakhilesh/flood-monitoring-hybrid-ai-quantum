"""
test_quantum_model.py — Deterministic unit tests for the quantum risk engine.

These tests verify circuit construction and output range without requiring a
running server. AerSimulator is called directly (no mocking needed) because
it is a local, fast, dependency-free simulator.
"""

from __future__ import annotations

import math
import pytest

from quantum_model import (
    SHOTS,
    QuantumRiskResult,
    _build_circuit,
    compute_quantum_risk,
)


# ──────────────────────────────────────────────────────────────────────────────
# Circuit construction tests
# ──────────────────────────────────────────────────────────────────────────────

def test_build_circuit_has_correct_structure():
    """Circuit must have 2 qubits, 2 classical bits, and 4 instructions."""
    qc = _build_circuit(math.pi / 2, math.pi / 4)
    assert qc.num_qubits == 2
    assert qc.num_clbits == 2
    # ry(q0), ry(q1), cx(q0,q1), measure x2 = 4 operations
    assert qc.size() == 5


def test_build_circuit_zero_angles_is_valid():
    """Zero-angle circuit is valid (all qubits start |0>)."""
    qc = _build_circuit(0.0, 0.0)
    assert qc.num_qubits == 2


# ──────────────────────────────────────────────────────────────────────────────
# Output range tests
# ──────────────────────────────────────────────────────────────────────────────

def test_quantum_risk_output_is_in_unit_interval():
    """quantumRiskScore must always be in [0, 1]."""
    result = compute_quantum_risk(flood_probability=0.7, predicted_level=1.5)
    assert isinstance(result, QuantumRiskResult)
    assert 0.0 <= result.quantum_risk_score <= 1.0


def test_quantum_risk_zero_inputs_gives_low_score():
    """
    With both inputs at 0, both RY angles are 0, qubits stay |0>, so P(|11>) ~ 0.
    We allow a small tolerance for shot noise.
    """
    result = compute_quantum_risk(flood_probability=0.0, predicted_level=0.0)
    assert result.quantum_risk_score < 0.05, (
        f"Expected near-zero score for zero inputs, got {result.quantum_risk_score}"
    )


def test_quantum_risk_max_inputs_gives_high_score():
    """
    With both inputs at maximum (1.0 and 100.0), both RY angles = pi,
    so each qubit is in |1> state. P(|11>) should be close to 1.0.
    """
    result = compute_quantum_risk(flood_probability=1.0, predicted_level=100.0)
    assert result.quantum_risk_score > 0.90, (
        f"Expected high score for max inputs, got {result.quantum_risk_score}"
    )


def test_quantum_risk_output_is_float():
    """Return type must be a Python float."""
    result = compute_quantum_risk(flood_probability=0.5, predicted_level=2.0)
    assert isinstance(result.quantum_risk_score, float)


# ──────────────────────────────────────────────────────────────────────────────
# Validation tests
# ──────────────────────────────────────────────────────────────────────────────

def test_invalid_flood_probability_above_one_raises():
    with pytest.raises(ValueError, match="flood_probability"):
        compute_quantum_risk(flood_probability=1.5, predicted_level=1.0)


def test_invalid_flood_probability_negative_raises():
    with pytest.raises(ValueError, match="flood_probability"):
        compute_quantum_risk(flood_probability=-0.1, predicted_level=1.0)


def test_negative_predicted_level_raises():
    with pytest.raises(ValueError, match="predicted_level"):
        compute_quantum_risk(flood_probability=0.5, predicted_level=-1.0)
