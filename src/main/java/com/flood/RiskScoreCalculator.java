package com.flood;

/**
 * Centralized classical risk score policy for deterministic testing and
 * extensibility when hybrid quantum weighting is introduced in Phase 2.
 */
public final class RiskScoreCalculator {
    static final double FLOOD_PROBABILITY_WEIGHT = 0.6;
    static final double NORMALIZED_LEVEL_WEIGHT = 0.4;
    static final double NORMALIZATION_LEVEL_MAX = 4.0;

    private RiskScoreCalculator() {
    }

    public static double calculateClassicalRiskScore(double floodProbability, double predictedLevel) {
        double normalizedFloodProbability = clamp(floodProbability);
        double normalizedPredictedLevel = normalizePredictedLevel(predictedLevel);
        return clamp((FLOOD_PROBABILITY_WEIGHT * normalizedFloodProbability)
                + (NORMALIZED_LEVEL_WEIGHT * normalizedPredictedLevel));
    }

    static double normalizePredictedLevel(double predictedLevel) {
        return clamp(predictedLevel / NORMALIZATION_LEVEL_MAX);
    }

    private static double clamp(double value) {
        return Math.max(0.0, Math.min(1.0, value));
    }
}
