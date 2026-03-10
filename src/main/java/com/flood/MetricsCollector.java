package com.flood;

import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.LongAdder;

/**
 * Thread-safe rolling metrics collector for the hybrid risk analysis pipeline.
 *
 * <h2>Design decisions</h2>
 * <ul>
 *   <li><b>Singleton via enum</b> — guarantees exactly-once initialisation, thread safety,
 *       and serialization safety without double-checked locking boilerplate.</li>
 *   <li><b>LongAdder over AtomicLong</b> — under high-frequency sensor ticks, LongAdder
 *       outperforms AtomicLong for pure accumulation by reducing CAS contention
 *       through striped counters.</li>
 *   <li><b>Variance via Welford's online algorithm</b> — computes running variance of
 *       hybrid scores in a single pass without storing all samples, using only
 *       constant memory.</li>
 *   <li><b>No external dependency</b> — avoids Micrometer/Prometheus to keep the
 *       build simple; the {@link MetricsServer} serialises the snapshot to JSON
 *       using the already-present Jackson dependency.</li>
 * </ul>
 *
 * <p>Circuit breaker references are injected post-construction via
 * {@link #registerCircuitBreakers} to avoid circular dependency between
 * collector and clients.
 */
public enum MetricsCollector {
    INSTANCE;

    // ── Latency accumulators ─────────────────────────────────────────────────
    private final LongAdder classicalLatencySum = new LongAdder();
    private final LongAdder classicalLatencyCount = new LongAdder();
    private final LongAdder quantumLatencySum = new LongAdder();
    private final LongAdder quantumLatencyCount = new LongAdder();
    private final LongAdder totalLatencySum = new LongAdder();
    private final LongAdder totalLatencyCount = new LongAdder();

    // ── Drift tracking ───────────────────────────────────────────────────────
    private final LongAdder driftAlertCount = new LongAdder();
    private final LongAdder totalSampleCount = new LongAdder();

    // ── Hybrid score variance (Welford's online algorithm) ───────────────────
    // Welford's: mean_n = mean_(n-1) + (x - mean_(n-1)) / n
    //            M2_n  = M2_(n-1)  + (x - mean_(n-1)) * (x - mean_n)
    //            variance = M2_n / n
    // We use AtomicLong with scaled-integer representation for thread safety.
    private final AtomicLong welfordCount   = new AtomicLong(0);
    private volatile double welfordMean     = 0.0;
    private volatile double welfordM2       = 0.0;

    // ── Circuit breaker references (injected) ────────────────────────────────
    private volatile CircuitBreaker mlCircuitBreaker;
    private volatile CircuitBreaker quantumCircuitBreaker;

    /** Inject circuit breaker references after construction. */
    public void registerCircuitBreakers(
            CircuitBreaker mlBreaker, CircuitBreaker quantumBreaker) {
        this.mlCircuitBreaker = mlBreaker;
        this.quantumCircuitBreaker = quantumBreaker;
    }

    // ── Recording methods ────────────────────────────────────────────────────

    public void recordClassicalLatency(long latencyMs) {
        classicalLatencySum.add(latencyMs);
        classicalLatencyCount.increment();
    }

    public void recordQuantumLatency(long latencyMs) {
        quantumLatencySum.add(latencyMs);
        quantumLatencyCount.increment();
    }

    public void recordTotalLatency(long latencyMs) {
        totalLatencySum.add(latencyMs);
        totalLatencyCount.increment();
    }

    public void recordDriftAlert() {
        driftAlertCount.increment();
    }

    public void recordSample() {
        totalSampleCount.increment();
    }

    /** Update Welford running variance with a new hybrid risk score. */
    public synchronized void recordHybridScore(double score) {
        long n = welfordCount.incrementAndGet();
        double delta = score - welfordMean;
        welfordMean += delta / n;
        double delta2 = score - welfordMean;
        welfordM2 += delta * delta2;
    }

    // ── Snapshot ─────────────────────────────────────────────────────────────

    /** Immutable snapshot of all current metrics for JSON serialisation. */
    public record MetricsSnapshot(
            double avgClassicalLatencyMs,
            double avgQuantumLatencyMs,
            double avgTotalLatencyMs,
            double driftRate,
            double hybridVariance,
            boolean circuitBreakerMlOpen,
            boolean circuitBreakerQuantumOpen) {}

    public MetricsSnapshot snapshot() {
        double avgClassical = average(classicalLatencySum, classicalLatencyCount);
        double avgQuantum   = average(quantumLatencySum,   quantumLatencyCount);
        double avgTotal     = average(totalLatencySum,     totalLatencyCount);

        long total = totalSampleCount.sum();
        double driftRate = total > 0 ? (double) driftAlertCount.sum() / total : 0.0;

        double variance;
        synchronized (this) {
            long n = welfordCount.get();
            variance = n > 1 ? welfordM2 / n : 0.0;
        }

        boolean mlOpen     = mlCircuitBreaker     != null && mlCircuitBreaker.isCurrentlyOpen();
        boolean quantumOpen = quantumCircuitBreaker != null && quantumCircuitBreaker.isCurrentlyOpen();

        return new MetricsSnapshot(avgClassical, avgQuantum, avgTotal,
                driftRate, variance, mlOpen, quantumOpen);
    }

    private static double average(LongAdder sum, LongAdder count) {
        long c = count.sum();
        return c > 0 ? (double) sum.sum() / c : 0.0;
    }
}
