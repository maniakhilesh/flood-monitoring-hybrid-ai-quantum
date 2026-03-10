package com.flood;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

/**
 * Unit tests for {@link HybridRiskAggregator}.
 *
 * Tests cover:
 *  - Correct equal-weight blending
 *  - Upper clamping (inputs above 1.0)
 *  - Lower clamping (both inputs zero)
 *  - Graceful quantum-fallback scenario
 *  - Positive quantumAmplification
 *  - Negative quantumAmplification
 *  - Zero quantumAmplification
 */
class QuantumRiskAggregatorTest {

    // ── Hybrid score blending ─────────────────────────────────────────────────

    @Test
    void shouldBlendWithDefaultAdaptiveWeights() {
        // Default: classicalWeight=0.6, quantumWeight=0.4
        // hybrid = 0.6 * 0.6 + 0.4 * 0.4 = 0.36 + 0.16 = 0.52
        var result = HybridRiskAggregator.aggregate(0.6, 0.4);
        assertEquals(0.52, result.hybridRiskScore(), 0.0001);
    }

    @Test
    void shouldClampAboveOne() {
        var result = HybridRiskAggregator.aggregate(1.0, 1.0);
        assertEquals(1.0, result.hybridRiskScore(), 0.0001);
    }

    @Test
    void shouldReturnZeroWhenBothInputsAreZero() {
        var result = HybridRiskAggregator.aggregate(0.0, 0.0);
        assertEquals(0.0, result.hybridRiskScore(), 0.0001);
    }

    @Test
    void shouldReturnClassicalScoreWhenQuantumFallbackEqualsClassical() {
        double classical = 0.72;
        var result = HybridRiskAggregator.aggregate(classical, classical);
        assertEquals(classical, result.hybridRiskScore(), 0.0001);
    }

    @Test
    void shouldProduceHighScoreForHighRiskInputs() {
        // hybrid = 0.9 * 0.6 + 0.8 * 0.4 = 0.54 + 0.32 = 0.86
        var result = HybridRiskAggregator.aggregate(0.9, 0.8);
        assertEquals(0.86, result.hybridRiskScore(), 0.0001);
    }

    // ── Quantum amplification ─────────────────────────────────────────────────

    @Test
    void shouldComputePositiveAmplificationWhenQuantumHigherThanClassical() {
        // classical=0.4, quantum=0.8 → hybrid = 0.4*0.6 + 0.8*0.4 = 0.56
        // amplification = 0.56 - 0.4 = +0.16
        var result = HybridRiskAggregator.aggregate(0.4, 0.8);
        assertEquals(0.56, result.hybridRiskScore(), 0.0001);
        assertEquals(0.16, result.quantumAmplification(), 0.0001,
                "Positive amplification expected when quantum > classical");
    }

    @Test
    void shouldComputeNegativeAmplificationWhenQuantumLowerThanClassical() {
        // classical=0.8, quantum=0.4 → hybrid = 0.8*0.6 + 0.4*0.4 = 0.64
        // amplification = 0.64 - 0.8 = -0.16
        var result = HybridRiskAggregator.aggregate(0.8, 0.4);
        assertEquals(0.64, result.hybridRiskScore(), 0.0001);
        assertEquals(-0.16, result.quantumAmplification(), 0.0001,
                "Negative amplification expected when quantum < classical");
    }

    @Test
    void shouldComputeZeroAmplificationWhenScoresAreEqual() {
        // classical == quantum → hybrid == classical, amplification == 0
        var result = HybridRiskAggregator.aggregate(0.5, 0.5);
        assertEquals(0.0, result.quantumAmplification(), 0.0001,
                "Zero amplification expected when classical equals quantum");
    }

    @Test
    void amplificationIsNotClampedWhenHybridNearBoundary() {
        // With classical=1.0, quantum=0.0, hybrid=0.5, amplification=-0.5.
        // Amplification must reflect the true signed deviation, not be clamped.
        var result = HybridRiskAggregator.aggregate(1.0, 0.0);
        assertTrue(result.quantumAmplification() < 0,
                "Amplification must be negative when hybrid < classical");
    }
}
