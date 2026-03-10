package com.flood;

/**
 * Classical ML service prediction payload — includes round-trip latency for
 * observability tracking through the full hybrid analysis pipeline.
 */
public record MlPrediction(
        double floodProbability,
        double predictedLevel,
        long latencyMs) {
}
