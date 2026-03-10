package com.flood;

/**
 * Immutable risk analysis output — Phase 3 extended schema.
 *
 * <p>All fields are written to Firebase RTDB and consumed by the React dashboard.
 * The {@link #classical} factory provides backward-compatible construction for
 * fallback paths and unit tests.
 */
public record RiskAnalysis(
        // ── Risk scores ─────────────────────────────────────────────────────
        double floodProbability,
        double predictedLevel,
        double classicalRiskScore,
        double quantumRiskScore,
        double hybridRiskScore,

        // ── Quantum deviation ────────────────────────────────────────────────
        double quantumAmplification,

        // ── Service latencies ────────────────────────────────────────────────
        long classicalLatencyMs,
        long quantumLatencyMs,
        long totalLatencyMs,

        // ── Drift monitoring ─────────────────────────────────────────────────
        double rollingAverage,
        double drift,
        boolean driftAlert,

        // ── Adaptive weighting (Phase 3) ─────────────────────────────────────
        double classicalWeightUsed,
        double quantumWeightUsed) {

    /**
     * Factory: classical-only analysis with all Phase 2.5+ observability fields zeroed.
     * Used by {@link ClassicalRiskAnalyzer} and fallback paths.
     */
    public static RiskAnalysis classical(
            double floodProbability,
            double predictedLevel,
            double classicalRiskScore,
            long classicalLatencyMs) {
        return new RiskAnalysis(
                floodProbability, predictedLevel,
                classicalRiskScore, 0.0, 0.0,
                0.0,
                classicalLatencyMs, 0L, classicalLatencyMs,
                0.0, 0.0, false,
                HybridRiskAggregator.DEFAULT_CLASSICAL_WEIGHT,
                HybridRiskAggregator.DEFAULT_QUANTUM_WEIGHT);
    }
}
