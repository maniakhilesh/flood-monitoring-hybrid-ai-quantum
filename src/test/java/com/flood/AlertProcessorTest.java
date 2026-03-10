package com.flood;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class AlertProcessorTest {

    @Test
    void shouldIdentifyCriticalAlertAtAndAboveThreshold() {
        assertTrue(AlertProcessor.isAlertLevel(2.0));
        assertTrue(AlertProcessor.isAlertLevel(2.5));
    }

    @Test
    void shouldNotIdentifyCriticalAlertBelowThreshold() {
        assertFalse(AlertProcessor.isAlertLevel(1.99));
    }

    @Test
    void shouldIdentifyApproachingAlertWithinExpectedBand() {
        assertTrue(AlertProcessor.isApproachingAlertLevel(1.8));
        assertTrue(AlertProcessor.isApproachingAlertLevel(1.99));
    }

    @Test
    void shouldNotIdentifyApproachingAlertOutsideBand() {
        assertFalse(AlertProcessor.isApproachingAlertLevel(1.79));
        assertFalse(AlertProcessor.isApproachingAlertLevel(2.0));
    }
}
