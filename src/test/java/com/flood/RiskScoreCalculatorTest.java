package com.flood;

import static org.junit.jupiter.api.Assertions.assertEquals;
import org.junit.jupiter.api.Test;

class RiskScoreCalculatorTest {

    @Test
    void shouldCalculateWeightedClassicalRiskScore() {
        double score = RiskScoreCalculator.calculateClassicalRiskScore(0.8, 2.0);
        assertEquals(0.68, score, 0.0001);
    }

    @Test
    void shouldClampRiskScoreWithinBounds() {
        double score = RiskScoreCalculator.calculateClassicalRiskScore(2.0, 10.0);
        assertEquals(1.0, score, 0.0001);
    }

    @Test
    void shouldNormalizePredictedLevelSafely() {
        assertEquals(0.5, RiskScoreCalculator.normalizePredictedLevel(2.0), 0.0001);
        assertEquals(0.0, RiskScoreCalculator.normalizePredictedLevel(-2.0), 0.0001);
    }
}
