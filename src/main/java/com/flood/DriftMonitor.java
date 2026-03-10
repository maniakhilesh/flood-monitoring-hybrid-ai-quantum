package com.flood;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.logging.Logger;

/**
 * Thread-safe rolling-window drift monitor for hybrid risk scores.
 *
 * <h2>Algorithm</h2>
 * <pre>
 *   1. Maintain the last N hybrid scores in a circular buffer (ArrayDeque).
 *   2. rollingAverage = mean of the buffer.
 *   3. drift          = currentScore - rollingAverage
 *   4. driftAlert     = |drift| > DRIFT_THRESHOLD
 * </pre>
 *
 * <h2>Design decisions</h2>
 * <ul>
 *   <li><b>No static state</b> — {@code DriftMonitor} is instantiated once in
 *       {@link QuantumRiskAnalyzer} and injected, so it has a well-defined
 *       lifecycle and is testable in isolation.</li>
 *   <li><b>Thread-safe via synchronized</b> — {@link VirtualSensor} runs in a
 *       single-threaded scheduler but the {@code thenCompose} chain executes on
 *       the ForkJoinPool. Synchronized ensures the deque is never corrupted by
 *       concurrent access from parallel sensor ticks if the interval is ever
 *       reduced below the analysis round-trip time.</li>
 *   <li><b>ArrayDeque as circular buffer</b> — O(1) add-to-tail, O(1) remove-from-head,
 *       O(N) average computation; ideal for a fixed-size window of N ≤ 20.</li>
 *   <li><b>Bootstrap behaviour</b> — when the buffer has fewer than WINDOW_SIZE
 *       entries (system just started), the rolling average is computed from however
 *       many samples are available. This avoids a "cold start" alert storm and
 *       produces a valid (if less statistically stable) drift reading immediately.</li>
 * </ul>
 */
public final class DriftMonitor {

    private static final Logger LOGGER = Logger.getLogger(DriftMonitor.class.getName());

    /** Number of scores retained in the rolling window. */
    static final int WINDOW_SIZE = 20;

    /**
     * Absolute drift threshold above which a risk shift is flagged.
     * Value of 0.15 means "if the current score deviates more than 15 percentage
     * points from the rolling mean, alert the operator."
     */
    static final double DRIFT_THRESHOLD = 0.15;

    /** Circular buffer holding the last WINDOW_SIZE hybrid risk scores. */
    private final Deque<Double> window = new ArrayDeque<>(WINDOW_SIZE + 1);

    /**
     * Immutable snapshot of a single drift observation.
     *
     * @param rollingAverage Rolling mean of recent hybrid scores.
     * @param drift          currentScore - rollingAverage (signed).
     * @param driftAlert     True when |drift| exceeds {@link #DRIFT_THRESHOLD}.
     */
    public record DriftResult(double rollingAverage, double drift, boolean driftAlert) {}

    /**
     * Record a new hybrid risk score and return the current drift observation.
     *
     * <p>This method is the single point of entry for updating state. All reads
     * and writes to {@code window} are guarded by {@code synchronized(this)} to
     * prevent concurrent corruption.
     *
     * @param currentHybridScore Latest hybrid risk score in [0, 1].
     * @return {@link DriftResult} computed from the updated window.
     */
    public synchronized DriftResult record(double currentHybridScore) {
        // Evict oldest entry when window is full to maintain fixed size.
        if (window.size() == WINDOW_SIZE) {
            window.pollFirst();
        }
        window.addLast(currentHybridScore);

        double rollingAverage = computeMean();
        double drift = currentHybridScore - rollingAverage;
        boolean driftAlert = Math.abs(drift) > DRIFT_THRESHOLD;
        lastDrift = drift;

        if (driftAlert) {
            LOGGER.warning(String.format(
                    "RISK DRIFT ALERT — current=%.4f rollingAvg=%.4f drift=%.4f (threshold=%.2f)",
                    currentHybridScore, rollingAverage, drift, DRIFT_THRESHOLD));
        }

        return new DriftResult(rollingAverage, drift, driftAlert);
    }

    /** Compute the arithmetic mean of all values currently in the window. */
    private double computeMean() {
        double sum = 0.0;
        for (double v : window) {
            sum += v;
        }
        return window.isEmpty() ? 0.0 : sum / window.size();
    }

    /** Returns the current number of observations in the window (for testing). */
    synchronized int windowSize() {
        return window.size();
    }

    /**
     * Returns the drift value from the most recent {@link #record} call without
     * modifying the window. Used by {@link HybridRiskAggregator} to retrieve the
     * current drift signal before the next sample is recorded, so that adaptive
     * weighting is based on the most recently observed drift trend.
     *
     * @return Last computed drift, or 0.0 if no samples have been recorded yet.
     */
    public synchronized double getLastDrift() {
        return lastDrift;
    }

    // ── Last drift cache ──────────────────────────────────────────────────────
    private double lastDrift = 0.0;
}
