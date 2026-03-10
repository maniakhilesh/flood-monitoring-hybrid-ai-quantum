package com.flood;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

/**
 * Unit tests for {@link DriftMonitor}.
 *
 * Tests cover:
 *  - Stable window (no drift expected)
 *  - Sudden upward spike (positive drift alert)
 *  - Sudden downward drop (negative drift alert)
 *  - Boundary case at exactly the threshold (no alert)
 *  - Boundary case just above threshold (alert)
 *  - Rolling window eviction (window size capped)
 */
class DriftMonitorTest {

    private DriftMonitor monitor;

    @BeforeEach
    void setUp() {
        monitor = new DriftMonitor();
    }

    @Test
    void shouldNotAlertOnStableValues() {
        // Feed 20 identical scores — rolling avg == current, drift == 0.
        for (int i = 0; i < DriftMonitor.WINDOW_SIZE; i++) {
            monitor.record(0.5);
        }
        DriftMonitor.DriftResult result = monitor.record(0.5);

        assertEquals(0.5, result.rollingAverage(), 0.001);
        assertEquals(0.0, result.drift(), 0.001);
        assertFalse(result.driftAlert(), "No drift alert expected for stable input");
    }

    @Test
    void shouldDetectSuddenUpwardSpike() {
        // Fill window with low stable values then inject a high spike.
        for (int i = 0; i < DriftMonitor.WINDOW_SIZE; i++) {
            monitor.record(0.2);
        }
        // After 20 × 0.2, avg ≈ 0.2. Spike at 0.9 → drift ≈ +0.7 >> 0.15.
        DriftMonitor.DriftResult result = monitor.record(0.9);

        assertTrue(result.drift() > DriftMonitor.DRIFT_THRESHOLD,
                "Expected positive drift > threshold for spike");
        assertTrue(result.driftAlert(), "Drift alert expected for sudden spike");
    }

    @Test
    void shouldDetectSuddenDownwardDrop() {
        // Fill window with high stable values then inject a sharp drop.
        for (int i = 0; i < DriftMonitor.WINDOW_SIZE; i++) {
            monitor.record(0.8);
        }
        // After 20 × 0.8, avg ≈ 0.8. Drop to 0.1 → drift ≈ -0.7 << -0.15.
        DriftMonitor.DriftResult result = monitor.record(0.1);

        assertTrue(result.drift() < -DriftMonitor.DRIFT_THRESHOLD,
                "Expected negative drift < -threshold for sudden drop");
        assertTrue(result.driftAlert(), "Drift alert expected for sudden drop");
    }

    @Test
    void shouldNotAlertAtExactThresholdBoundary() {
        // Fill with 0.5, then record 0.5 + THRESHOLD exactly → |drift| = threshold,
        // which is NOT strictly greater-than, so no alert.
        for (int i = 0; i < DriftMonitor.WINDOW_SIZE; i++) {
            monitor.record(0.5);
        }
        double atBoundary = 0.5 + DriftMonitor.DRIFT_THRESHOLD;
        DriftMonitor.DriftResult result = monitor.record(atBoundary);

        // drift ≈ THRESHOLD (avg shifts slightly because the new value enters window)
        // The key contract: |drift| <= THRESHOLD must not alert.
        assertFalse(result.driftAlert(),
                "No drift alert expected when |drift| equals threshold exactly");
    }

    @Test
    void shouldAlertJustAboveThreshold() {
        for (int i = 0; i < DriftMonitor.WINDOW_SIZE; i++) {
            monitor.record(0.5);
        }
        // Inject a value that produces drift just above the threshold.
        double justAbove = 0.5 + DriftMonitor.DRIFT_THRESHOLD + 0.01;
        DriftMonitor.DriftResult result = monitor.record(justAbove);

        assertTrue(result.driftAlert(),
                "Drift alert expected just above threshold");
    }

    @Test
    void shouldCapWindowAtMaxSize() {
        for (int i = 0; i < DriftMonitor.WINDOW_SIZE + 10; i++) {
            monitor.record(0.5);
        }
        assertEquals(DriftMonitor.WINDOW_SIZE, monitor.windowSize(),
                "Window must not exceed WINDOW_SIZE");
    }
}
