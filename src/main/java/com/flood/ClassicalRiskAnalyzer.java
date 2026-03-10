package com.flood;

import java.util.concurrent.CompletableFuture;
import java.util.logging.Level;
import java.util.logging.Logger;

/**
 * Phase 1 implementation that uses classical ML predictions and deterministic
 * fallback logic when the ML microservice is unavailable.
 */
public class ClassicalRiskAnalyzer implements RiskAnalyzer {
    private static final Logger LOGGER = Logger.getLogger(ClassicalRiskAnalyzer.class.getName());

    private final MlPredictionClient mlPredictionClient;

    public ClassicalRiskAnalyzer(MlPredictionClient mlPredictionClient) {
        this.mlPredictionClient = mlPredictionClient;
    }

    @Override
    public CompletableFuture<RiskAnalysis> analyze(double waterLevel, double rateOfChange) {
        return mlPredictionClient.predictAsync(waterLevel, rateOfChange)
                .handle((prediction, throwable) -> {
                    MlPrediction finalPrediction = prediction;
                    if (throwable != null) {
                        LOGGER.log(Level.WARNING,
                                "ML service unavailable; using classical fallback risk estimation.",
                                throwable);
                        finalPrediction = fallbackPrediction(waterLevel, rateOfChange);
                    }

                    double score = RiskScoreCalculator.calculateClassicalRiskScore(
                            finalPrediction.floodProbability(),
                            finalPrediction.predictedLevel());

                    return RiskAnalysis.classical(
                            finalPrediction.floodProbability(),
                            finalPrediction.predictedLevel(),
                            score,
                            finalPrediction.latencyMs());
                });
    }

    private MlPrediction fallbackPrediction(double waterLevel, double rateOfChange) {
        double predictedLevel = Math.max(0.0, waterLevel + rateOfChange);
        double floodProbability = clamp(((waterLevel / 2.5) * 0.7) + (Math.max(rateOfChange, 0.0) * 0.3));
        // latencyMs = 0 signals this was a local fallback, not a real HTTP call.
        return new MlPrediction(floodProbability, predictedLevel, 0L);
    }

    private static double clamp(double value) {
        return Math.max(0.0, Math.min(1.0, value));
    }
}
