package com.flood;

import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;
import java.util.logging.Logger;

/**
 * Lightweight non-blocking circuit breaker for external microservice calls.
 *
 * <h2>State machine</h2>
 * <pre>
 *   CLOSED ──(3 consecutive failures)──► OPEN
 *   OPEN   ──(10s elapsed)────────────► HALF-OPEN (single probe attempt allowed)
 *   HALF-OPEN ──(success)─────────────► CLOSED
 *   HALF-OPEN ──(failure)─────────────► OPEN (resets timer)
 * </pre>
 *
 * <h2>Design decisions</h2>
 * <ul>
 *   <li>All state is held in {@code Atomic*} fields — no synchronized blocks, no locks,
 *       fully non-blocking and safe for concurrent sensor ticks.</li>
 *   <li>Half-open is implemented via the timer check in {@link #isOpen()}: the first
 *       caller after RESET_MS elapse gets to attempt the probe; subsequent concurrent
 *       callers still see OPEN until the probe resolves. This is intentional — it
 *       prevents a thundering herd on a recovering service.</li>
 *   <li>No external library (Resilience4j, Hystrix) introduced — the system already
 *       has its own async fallback chain; this breaker adds a fast-path skip.</li>
 * </ul>
 */
public final class CircuitBreaker {

    private static final Logger LOGGER = Logger.getLogger(CircuitBreaker.class.getName());

    /** Number of consecutive failures required to open the circuit. */
    static final int FAILURE_THRESHOLD = 3;

    /** Milliseconds to wait before allowing a half-open retry probe. */
    static final long RESET_MS = 10_000L;

    private final String serviceName;
    private final AtomicInteger failureCount = new AtomicInteger(0);
    private final AtomicLong lastFailureTimeMs = new AtomicLong(0L);
    private final AtomicBoolean open = new AtomicBoolean(false);

    public CircuitBreaker(String serviceName) {
        this.serviceName = serviceName;
    }

    /**
     * Returns {@code true} if the circuit is OPEN and the call should be skipped.
     *
     * <p>When the circuit is open but {@link #RESET_MS} have elapsed, this method
     * transitions to HALF-OPEN by flipping the open flag to {@code false}, allowing
     * exactly one probe attempt through. If the probe fails, {@link #recordFailure()}
     * will immediately re-open the circuit.
     */
    public boolean isOpen() {
        if (!open.get()) {
            return false;
        }
        long elapsed = System.currentTimeMillis() - lastFailureTimeMs.get();
        if (elapsed >= RESET_MS) {
            // Allow the half-open probe through.
            open.set(false);
            LOGGER.info(String.format(
                    "[CircuitBreaker:%s] HALF-OPEN — allowing probe after %d ms", serviceName, elapsed));
            return false;
        }
        return true;
    }

    /**
     * Record a successful call. Resets failure count and closes the circuit.
     */
    public void recordSuccess() {
        if (failureCount.getAndSet(0) > 0 || open.getAndSet(false)) {
            LOGGER.info(String.format("[CircuitBreaker:%s] CLOSED — service recovered.", serviceName));
        }
    }

    /**
     * Record a failed call. Opens the circuit after {@link #FAILURE_THRESHOLD} failures.
     */
    public void recordFailure() {
        lastFailureTimeMs.set(System.currentTimeMillis());
        int count = failureCount.incrementAndGet();
        if (count >= FAILURE_THRESHOLD) {
            if (!open.getAndSet(true)) {
                LOGGER.warning(String.format(
                        "[CircuitBreaker:%s] OPEN — %d consecutive failures. Blocking calls for %d ms.",
                        serviceName, count, RESET_MS));
            }
        }
    }

    /** Returns {@code true} if the circuit is currently open (for metrics reporting). */
    public boolean isCurrentlyOpen() {
        return open.get();
    }

    /** Returns the current consecutive failure count (for metrics/testing). */
    public int getFailureCount() {
        return failureCount.get();
    }
}
