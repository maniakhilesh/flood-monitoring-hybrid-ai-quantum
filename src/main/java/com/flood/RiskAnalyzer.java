package com.flood;

import java.util.concurrent.CompletableFuture;

/**
 * RiskAnalyzer abstracts risk scoring so Phase 2 can add a QuantumRiskAnalyzer
 * without changing sensor ingestion and dashboard contracts.
 */
public interface RiskAnalyzer {
    CompletableFuture<RiskAnalysis> analyze(double waterLevel, double rateOfChange);
}
