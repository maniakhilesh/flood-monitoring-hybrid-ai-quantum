package com.flood;

/**
 * Aggregates classical and quantum risk scores using an adaptive weighting policy.
 *
 * <h2>Phase 3 Adaptive Weighting Formula</h2>
 * <pre>
 *   Base weights:
 *     classicalWeight = 0.6
 *     quantumWeight   = 0.4
 *
 *   Adjustment 1 — High drift (trust the quantum signal more when the system
 *                  is experiencing unusual risk evolution):
 *     if |drift| > 0.2 → quantumWeight = 0.7, classicalWeight = 0.3
 *
 *   Adjustment 2 — Slow quantum (penalise a lagging quantum service to avoid
 *                  the hybrid score being dominated by stale data):
 *     if quantumLatencyMs > 300 → quantumWeight -= 0.2, classicalWeight += 0.2
 *
 *   Post-adjustments:
 *     Clamp each weight to [0, 1].
 *     Normalise so classicalWeight + quantumWeight == 1.0.
 *
 *   Final score:
 *     hybridScore = clamp(classicalWeight × classicalScore + quantumWeight × quantumScore)
 *
 *   Amplification (signed deviation, NOT clamped — preserves directional info):
 *     quantumAmplification = hybridScore − classicalScore
 * </pre>
 *
 * <h2>Backward compatibility</h2>
 * The zero-arg override {@link #aggregate(double, double)} delegates to the full
 * method with neutral drift (0.0) and zero latency (0 ms), producing the Phase 2
 * default weights (0.6 / 0.4). Existing tests continue to pass unchanged.
 */
public final class HybridRiskAggregator {

    // ── Default weights ───────────────────────────────────────────────────────
    static final double DEFAULT_CLASSICAL_WEIGHT = 0.6;
    static final double DEFAULT_QUANTUM_WEIGHT   = 0.4;

    // ── Adaptive policy thresholds ────────────────────────────────────────────
    /** Drift magnitude above which quantum weight is boosted. */
    static final double HIGH_DRIFT_THRESHOLD    = 0.2;
    /** Quantum call latency (ms) above which quantum weight is penalised. */
    static final long   HIGH_LATENCY_THRESHOLD_MS = 300L;

    private HybridRiskAggregator() {}

    /**
     * Full aggregation with adaptive weighting.
     *
     * @param classicalRiskScore  Score in [0, 1] from the ML layer.
     * @param quantumRiskScore    Score in [0, 1] from the Qiskit Aer layer.
     * @param drift               Most recent hybrid drift (signed).
     * @param quantumLatencyMs    Round-trip latency of the quantum call (0 if fallback used).
     * @return {@link AggregationResult} with hybrid score, amplification, and weights used.
     */
    public static AggregationResult aggregate(
            double classicalRiskScore,
            double quantumRiskScore,
            double drift,
            long quantumLatencyMs) {

        double cw = DEFAULT_CLASSICAL_WEIGHT;
        double qw = DEFAULT_QUANTUM_WEIGHT;

        // Adjustment 1: significant drift → boost quantum signal.
        if (Math.abs(drift) > HIGH_DRIFT_THRESHOLD) {
            cw = 0.3;
            qw = 0.7;
        }

        // Adjustment 2: slow quantum service → reduce quantum influence.
        if (quantumLatencyMs > HIGH_LATENCY_THRESHOLD_MS) {
            qw -= 0.2;
            cw += 0.2;
        }

        // Clamp individual weights before normalisation.
        cw = Math.max(0.0, Math.min(1.0, cw));
        qw = Math.max(0.0, Math.min(1.0, qw));

        // Normalise so they sum to 1.0.
        double total = cw + qw;
        if (total > 0.0) {
            cw /= total;
            qw /= total;
        } else {
            cw = 0.5;
            qw = 0.5;
        }

        double hybrid = clamp(cw * classicalRiskScore + qw * quantumRiskScore);
        double amplification = hybrid - classicalRiskScore;

        return new AggregationResult(hybrid, amplification, cw, qw);
    }

    /**
     * Backward-compatible override using neutral (zero) drift and zero latency.
     * Produces the default 0.6 / 0.4 weighting — used by tests and fallback paths.
     */
    public static AggregationResult aggregate(double classicalRiskScore, double quantumRiskScore) {
        return aggregate(classicalRiskScore, quantumRiskScore, 0.0, 0L);
    }

    // ── Result record ─────────────────────────────────────────────────────────

    /**
     * Immutable aggregation result.
     *
     * @param hybridRiskScore       Blended score clamped to [0, 1].
     * @param quantumAmplification  hybridScore − classicalScore (signed, not clamped).
     * @param classicalWeightUsed   Normalised weight applied to classical score.
     * @param quantumWeightUsed     Normalised weight applied to quantum score.
     */
    public record AggregationResult(
            double hybridRiskScore,
            double quantumAmplification,
            double classicalWeightUsed,
            double quantumWeightUsed) {}

    private static double clamp(double v) {
        return Math.max(0.0, Math.min(1.0, v));
    }
}
