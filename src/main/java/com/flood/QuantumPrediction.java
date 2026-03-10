package com.flood;

/**
 * Quantum microservice prediction payload — includes round-trip latency for
 * observability tracking through the full hybrid analysis pipeline.
 */
public record QuantumPrediction(
        double quantumRiskScore,
        long latencyMs) {
}
