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
 * HTTP client wrapper for the classical AI prediction microservice.
 *
 * <p>Phase 3: integrates a {@link CircuitBreaker} that short-circuits calls
 * after 3 consecutive failures and re-probes after 10 seconds. When the
 * circuit is open, {@link #predictAsync} returns a failed future so that
 * {@link ClassicalRiskAnalyzer}'s existing {@code .handle()} fallback fires
 * immediately without waiting for a network timeout.
 */
public class MlPredictionClient {
    private static final Logger LOGGER = Logger.getLogger(MlPredictionClient.class.getName());
    private static final ObjectMapper OBJECT_MAPPER = new ObjectMapper();
    private static final String ML_SERVICE_URL_ENV = "ML_SERVICE_URL";
    private static final String DEFAULT_ML_SERVICE_URL = "http://localhost:8000";

    private final HttpClient httpClient;
    private final URI predictUri;
    final CircuitBreaker circuitBreaker = new CircuitBreaker("ml-service");

    public MlPredictionClient() {
        this(
                HttpClient.newBuilder()
                        .connectTimeout(Duration.ofSeconds(1))
                        .build(),
                resolvePredictUri());
    }

    MlPredictionClient(HttpClient httpClient, URI predictUri) {
        this.httpClient = httpClient;
        this.predictUri = predictUri;
    }

    public CompletableFuture<MlPrediction> predictAsync(double waterLevel, double rateOfChange) {
        // Circuit open → skip network call and let caller's fallback handle it.
        if (circuitBreaker.isOpen()) {
            LOGGER.warning("[ML] Circuit OPEN — skipping call, returning failed future.");
            return CompletableFuture.failedFuture(
                    new IllegalStateException("ML service circuit breaker is OPEN."));
        }

        String payload;
        try {
            payload = OBJECT_MAPPER.writeValueAsString(Map.of(
                    "waterLevel", waterLevel,
                    "rateOfChange", rateOfChange));
        } catch (JsonProcessingException e) {
            return CompletableFuture.failedFuture(e);
        }

        HttpRequest request = HttpRequest.newBuilder(predictUri)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofMillis(1500))
                .POST(HttpRequest.BodyPublishers.ofString(payload))
                .build();

        long startNanos = System.nanoTime();

        LOGGER.info(() -> String.format("[ML] Calling %s | circuit=%s",
                predictUri, circuitBreaker.isCurrentlyOpen() ? "OPEN" : "CLOSED"));

        return httpClient.sendAsync(request, HttpResponse.BodyHandlers.ofString())
                .thenApply(response -> parseResponse(response, startNanos))
                .whenComplete((result, throwable) -> {
                    if (throwable != null) {
                        circuitBreaker.recordFailure();
                    } else {
                        circuitBreaker.recordSuccess();
                        MetricsCollector.INSTANCE.recordClassicalLatency(result.latencyMs());
                    }
                });
    }

    private MlPrediction parseResponse(HttpResponse<String> response, long startNanos) {
        long latencyMs = (System.nanoTime() - startNanos) / 1_000_000L;

        if (response.statusCode() < 200 || response.statusCode() > 299) {
            throw new IllegalStateException("ML service returned status " + response.statusCode());
        }

        try {
            MlPredictionResponse parsed = OBJECT_MAPPER.readValue(response.body(), MlPredictionResponse.class);
            if (parsed.floodProbability == null || parsed.predictedLevel == null) {
                throw new IllegalStateException("ML service response missing required fields.");
            }
            LOGGER.fine(() -> String.format("ML service latency: %d ms", latencyMs));
            return new MlPrediction(parsed.floodProbability, parsed.predictedLevel, latencyMs);
        } catch (JsonProcessingException e) {
            throw new IllegalStateException("Failed to parse ML service response.", e);
        }
    }

    private static URI resolvePredictUri() {
        String baseUrl = Optional.ofNullable(System.getenv(ML_SERVICE_URL_ENV))
                .filter(value -> !value.isBlank())
                .orElse(DEFAULT_ML_SERVICE_URL);

        String normalizedBase = baseUrl.endsWith("/") ? baseUrl.substring(0, baseUrl.length() - 1) : baseUrl;
        URI uri = URI.create(normalizedBase + "/predict");
        LOGGER.info(() -> "ML prediction endpoint configured: " + uri);
        return uri;
    }

    private static class MlPredictionResponse {
        public Double floodProbability;
        public Double predictedLevel;
    }
}
