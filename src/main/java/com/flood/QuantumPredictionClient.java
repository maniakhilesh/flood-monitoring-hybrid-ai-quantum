package com.flood;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.CompletableFuture;
import java.util.logging.Logger;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;

/**
 * Async HTTP client wrapper for the local Qiskit Aer quantum risk microservice.
 *
 * <p>Phase 3: integrates a {@link CircuitBreaker} that short-circuits calls
 * after 3 consecutive failures and re-probes after 10 seconds. When open,
 * returns a failed future so {@link QuantumRiskAnalyzer}'s fallback fires
 * immediately without occupying an HTTP thread.
 */
public class QuantumPredictionClient {

    private static final Logger LOGGER = Logger.getLogger(QuantumPredictionClient.class.getName());
    private static final ObjectMapper OBJECT_MAPPER = new ObjectMapper();
    private static final String QUANTUM_SERVICE_URL_ENV = "QUANTUM_SERVICE_URL";
    private static final String DEFAULT_QUANTUM_SERVICE_URL = "http://localhost:8001";

    private final HttpClient httpClient;
    private final URI quantumRiskUri;
    final CircuitBreaker circuitBreaker = new CircuitBreaker("quantum-service");

    public QuantumPredictionClient() {
        this(
                HttpClient.newBuilder()
                        .connectTimeout(Duration.ofSeconds(2))
                        .build(),
                resolveQuantumRiskUri());
    }

    /** Package-private constructor for unit testing with mock HTTP client. */
    QuantumPredictionClient(HttpClient httpClient, URI quantumRiskUri) {
        this.httpClient = httpClient;
        this.quantumRiskUri = quantumRiskUri;
    }

    public CompletableFuture<QuantumPrediction> predictAsync(
            double floodProbability, double predictedLevel) {

        // Circuit open → skip network call and let caller's fallback handle it.
        if (circuitBreaker.isOpen()) {
            LOGGER.warning("[Quantum] Circuit OPEN — skipping call, returning failed future.");
            return CompletableFuture.failedFuture(
                    new IllegalStateException("Quantum service circuit breaker is OPEN."));
        }

        String payload;
        try {
            payload = OBJECT_MAPPER.writeValueAsString(Map.of(
                    "floodProbability", floodProbability,
                    "predictedLevel", predictedLevel));
        } catch (JsonProcessingException e) {
            return CompletableFuture.failedFuture(e);
        }

        HttpRequest request = HttpRequest.newBuilder(quantumRiskUri)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofMillis(3000))
                .POST(HttpRequest.BodyPublishers.ofString(payload))
                .build();

        long startNanos = System.nanoTime();

        LOGGER.info(() -> String.format("[Quantum] Calling %s | circuit=%s",
                quantumRiskUri, circuitBreaker.isCurrentlyOpen() ? "OPEN" : "CLOSED"));

        return httpClient.sendAsync(request, HttpResponse.BodyHandlers.ofString())
                .thenApply(response -> parseResponse(response, startNanos))
                .whenComplete((result, throwable) -> {
                    if (throwable != null) {
                        circuitBreaker.recordFailure();
                    } else {
                        circuitBreaker.recordSuccess();
                        MetricsCollector.INSTANCE.recordQuantumLatency(result.latencyMs());
                    }
                });
    }

    private QuantumPrediction parseResponse(HttpResponse<String> response, long startNanos) {
        long latencyMs = (System.nanoTime() - startNanos) / 1_000_000L;

        if (response.statusCode() < 200 || response.statusCode() > 299) {
            throw new IllegalStateException(
                    "Quantum service returned HTTP " + response.statusCode());
        }
        try {
            QuantumPredictionResponse parsed = OBJECT_MAPPER.readValue(
                    response.body(), QuantumPredictionResponse.class);
            if (parsed.quantumRiskScore == null) {
                throw new IllegalStateException(
                        "Quantum service response missing 'quantumRiskScore' field.");
            }
            LOGGER.fine(() -> String.format("Quantum service latency: %d ms", latencyMs));
            return new QuantumPrediction(parsed.quantumRiskScore, latencyMs);
        } catch (JsonProcessingException e) {
            throw new IllegalStateException("Failed to parse quantum service response.", e);
        }
    }

    private static URI resolveQuantumRiskUri() {
        String baseUrl = Optional.ofNullable(System.getenv(QUANTUM_SERVICE_URL_ENV))
                .filter(v -> !v.isBlank())
                .orElse(DEFAULT_QUANTUM_SERVICE_URL);

        String normalizedBase = baseUrl.endsWith("/")
                ? baseUrl.substring(0, baseUrl.length() - 1)
                : baseUrl;

        URI uri = URI.create(normalizedBase + "/quantum-risk");
        LOGGER.info(() -> "Quantum risk endpoint configured: " + uri);
        return uri;
    }

    /** Jackson deserialization target — intentionally package-private. */
    private static class QuantumPredictionResponse {
        public Double quantumRiskScore;
    }
}
