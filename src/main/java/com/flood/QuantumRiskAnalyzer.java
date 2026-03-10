package com.flood;

import java.util.concurrent.CompletableFuture;
import java.util.logging.Level;
import java.util.logging.Logger;

/**
 * Phase 2.5 {@link RiskAnalyzer} — enriches classical ML predictions with a
 * local Qiskit Aer quantum risk score, blends via {@link HybridRiskAggregator},
 * computes quantum amplification, and feeds the rolling drift monitor.
 *
 * <p><b>Architecture decisions:</b>
 * <ul>
 *   <li>Wraps {@link ClassicalRiskAnalyzer} via composition so Phase 1 ML logic
 *       is fully reused without duplication.</li>
 *   <li>All remote calls are non-blocking async; the quantum call is chained
 *       onto the classical result via {@code thenCompose}.</li>
 *   <li>Total latency is measured from the moment {@link #analyze} is called to
 *       the moment the quantum response is processed, capturing both hops.</li>
 *   <li>{@link DriftMonitor} is injected (not statically held) so it has a
 *       deterministic lifecycle and is replaceable in tests.</li>
 *   <li>Quantum service failure falls back to classical score so hybrid output
 *       remains valid and the sensor loop is never interrupted.</li>
 * </ul>
 */
public class QuantumRiskAnalyzer implements RiskAnalyzer {

    private static final Logger LOGGER = Logger.getLogger(QuantumRiskAnalyzer.class.getName());

    private final ClassicalRiskAnalyzer classicalRiskAnalyzer;
    private final QuantumPredictionClient quantumPredictionClient;
    private final DriftMonitor driftMonitor;

    public QuantumRiskAnalyzer(
            ClassicalRiskAnalyzer classicalRiskAnalyzer,
            QuantumPredictionClient quantumPredictionClient,
            DriftMonitor driftMonitor) {
        this.classicalRiskAnalyzer = classicalRiskAnalyzer;
        this.quantumPredictionClient = quantumPredictionClient;
        this.driftMonitor = driftMonitor;
    }

    @Override
    public CompletableFuture<RiskAnalysis> analyze(double waterLevel, double rateOfChange) {
        // Capture analysis start here so totalLatency spans both service calls.
        long analysisStartNanos = System.nanoTime();

        return classicalRiskAnalyzer.analyze(waterLevel, rateOfChange)
                .thenCompose(classical -> enrichWithQuantum(classical, analysisStartNanos));
    }

    private CompletableFuture<RiskAnalysis> enrichWithQuantum(
            RiskAnalysis classical, long analysisStartNanos) {

        return quantumPredictionClient
                .predictAsync(classical.floodProbability(), classical.predictedLevel())
                .handle((quantumPrediction, throwable) -> {

                    long quantumLatencyMs;
                    double quantumRiskScore;

                    if (throwable != null) {
                        LOGGER.log(Level.WARNING,
                                "Quantum service unavailable; using classical score as quantum fallback.",
                                throwable);
                        // Graceful degradation: hybrid equals classical when quantum is down.
                        quantumRiskScore = classical.classicalRiskScore();
                        quantumLatencyMs = 0L;
                    } else {
                        quantumRiskScore = quantumPrediction.quantumRiskScore();
                        quantumLatencyMs = quantumPrediction.latencyMs();
                    }

                    // Total latency spans from analyze() invocation to now.
                    long totalLatencyMs = (System.nanoTime() - analysisStartNanos) / 1_000_000L;

                    LOGGER.info(String.format(
                            "Latency — classical: %d ms | quantum: %d ms | total: %d ms",
                            classical.classicalLatencyMs(), quantumLatencyMs, totalLatencyMs));

                    // Pass last drift and quantum latency to aggregator for adaptive weighting.
                    double lastDrift = driftMonitor.getLastDrift();
                    HybridRiskAggregator.AggregationResult aggregation =
                            HybridRiskAggregator.aggregate(
                                    classical.classicalRiskScore(),
                                    quantumRiskScore,
                                    lastDrift,
                                    quantumLatencyMs);

                    DriftMonitor.DriftResult drift = driftMonitor.record(aggregation.hybridRiskScore());

                    // Feed MetricsCollector for /metrics endpoint.
                    MetricsCollector.INSTANCE.recordTotalLatency(totalLatencyMs);
                    MetricsCollector.INSTANCE.recordSample();
                    MetricsCollector.INSTANCE.recordHybridScore(aggregation.hybridRiskScore());
                    if (drift.driftAlert()) {
                        MetricsCollector.INSTANCE.recordDriftAlert();
                    }

                    return new RiskAnalysis(
                            classical.floodProbability(),
                            classical.predictedLevel(),
                            classical.classicalRiskScore(),
                            quantumRiskScore,
                            aggregation.hybridRiskScore(),
                            aggregation.quantumAmplification(),
                            classical.classicalLatencyMs(),
                            quantumLatencyMs,
                            totalLatencyMs,
                            drift.rollingAverage(),
                            drift.drift(),
                            drift.driftAlert(),
                            aggregation.classicalWeightUsed(),
                            aggregation.quantumWeightUsed());
                });
    }
}
