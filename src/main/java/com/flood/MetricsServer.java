package com.flood;

import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.util.logging.Level;
import java.util.logging.Logger;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;

/**
 * Lightweight embedded HTTP server exposing a {@code GET /metrics} endpoint.
 *
 * <h2>Design decision</h2>
 * The project uses plain Java 21 with no Spring Boot dependency. Adding Spring
 * Boot solely for one metrics endpoint would bloat the build, triple startup
 * time, and introduce 50+ transitive dependencies. The JDK's built-in
 * {@code com.sun.net.httpserver.HttpServer} is production-stable, requires
 * zero new dependencies, and is perfectly sufficient for an internal sidecar
 * metrics port polled by a monitoring agent or health-check script.
 *
 * <p>The server binds on port {@value #METRICS_PORT} and returns a JSON payload
 * serialised from {@link MetricsCollector#snapshot()} via the Jackson
 * {@code ObjectMapper} already on the classpath.
 */
public final class MetricsServer {

    private static final Logger LOGGER = Logger.getLogger(MetricsServer.class.getName());
    static final int METRICS_PORT = 8080;
    private static final ObjectMapper MAPPER = new ObjectMapper();

    private final HttpServer server;

    public MetricsServer() throws IOException {
        server = HttpServer.create(new InetSocketAddress(METRICS_PORT), 0);
        server.createContext("/metrics", this::handleMetrics);
        server.createContext("/health",  this::handleHealth);
        server.setExecutor(null); // uses default (single-threaded) executor
    }

    public void start() {
        server.start();
        LOGGER.info(String.format("MetricsServer listening on port %d — GET /metrics, GET /health", METRICS_PORT));
    }

    public void stop() {
        server.stop(0);
        LOGGER.info("MetricsServer stopped.");
    }

    // ── Handlers ─────────────────────────────────────────────────────────────

    private void handleMetrics(HttpExchange exchange) throws IOException {
        if (!"GET".equalsIgnoreCase(exchange.getRequestMethod())) {
            sendResponse(exchange, 405, "{\"error\":\"Method Not Allowed\"}");
            return;
        }
        try {
            MetricsCollector.MetricsSnapshot snapshot = MetricsCollector.INSTANCE.snapshot();

            // Map to camelCase-free, underscore JSON to match the spec's schema.
            String json = MAPPER.writeValueAsString(new MetricsJsonView(snapshot));
            sendResponse(exchange, 200, json);
        } catch (Exception e) {
            LOGGER.log(Level.SEVERE, "Failed to serialise metrics snapshot.", e);
            sendResponse(exchange, 500, "{\"error\":\"Internal server error\"}");
        }
    }

    private void handleHealth(HttpExchange exchange) throws IOException {
        sendResponse(exchange, 200, "{\"status\":\"ok\",\"service\":\"flood-backend\"}");
    }

    private static void sendResponse(HttpExchange exchange, int status, String body) throws IOException {
        byte[] bytes = body.getBytes(java.nio.charset.StandardCharsets.UTF_8);
        exchange.getResponseHeaders().set("Content-Type", "application/json");
        exchange.sendResponseHeaders(status, bytes.length);
        try (OutputStream os = exchange.getResponseBody()) {
            os.write(bytes);
        }
    }

    // ── JSON view — maps MetricsSnapshot to underscore_case keys per spec ────

    @SuppressWarnings("unused") // fields read by Jackson
    private static final class MetricsJsonView {
        public final double avg_classical_latency_ms;
        public final double avg_quantum_latency_ms;
        public final double avg_total_latency_ms;
        public final double drift_rate;
        public final double hybrid_variance;
        public final boolean circuit_breaker_ml_open;
        public final boolean circuit_breaker_quantum_open;

        MetricsJsonView(MetricsCollector.MetricsSnapshot s) {
            this.avg_classical_latency_ms    = s.avgClassicalLatencyMs();
            this.avg_quantum_latency_ms      = s.avgQuantumLatencyMs();
            this.avg_total_latency_ms        = s.avgTotalLatencyMs();
            this.drift_rate                  = s.driftRate();
            this.hybrid_variance             = s.hybridVariance();
            this.circuit_breaker_ml_open     = s.circuitBreakerMlOpen();
            this.circuit_breaker_quantum_open = s.circuitBreakerQuantumOpen();
        }
    }
}
