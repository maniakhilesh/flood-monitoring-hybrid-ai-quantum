package com.flood;

import java.io.IOException;
import java.text.SimpleDateFormat;
import java.util.HashMap;
import java.util.Map;
import java.util.Random;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;
import java.util.logging.Level;
import java.util.logging.Logger;

import com.google.firebase.database.DatabaseReference;
import com.google.firebase.database.FirebaseDatabase;

public class VirtualSensor {

    private static final Logger LOGGER = Logger.getLogger(VirtualSensor.class.getName());
    private static final Random RANDOM = new Random();
    private static final double CAUTION_THRESHOLD = 1.5;
    private static final double ALERT_THRESHOLD = 2.0;
    private static final String SENSOR_PATH = "sensors/S001/latest";
    private static final SimpleDateFormat TIME_FORMAT = new SimpleDateFormat("HH:mm:ss");
    private static final MlPredictionClient ML_CLIENT = new MlPredictionClient();
    private static final QuantumPredictionClient QUANTUM_CLIENT = new QuantumPredictionClient();
    private static final RiskAnalyzer RISK_ANALYZER = new QuantumRiskAnalyzer(
            new ClassicalRiskAnalyzer(ML_CLIENT),
            QUANTUM_CLIENT,
            new DriftMonitor());

    static {
        // Register circuit breaker references so MetricsCollector can report their state.
        MetricsCollector.INSTANCE.registerCircuitBreakers(
                ML_CLIENT.circuitBreaker, QUANTUM_CLIENT.circuitBreaker);
    }
    private static ScheduledExecutorService scheduler;

    public static void startSimulation() throws IOException {
        if (scheduler != null && !scheduler.isShutdown()) {
            LOGGER.info("Virtual Sensor Simulation is already running.");
            return;
        }

        // Log resolved service URLs so they are visible in container logs.
        LOGGER.info(() -> String.format(
                "Startup config — ML_SERVICE_URL=%s | QUANTUM_SERVICE_URL=%s",
                System.getenv().getOrDefault("ML_SERVICE_URL", "http://localhost:8000"),
                System.getenv().getOrDefault("QUANTUM_SERVICE_URL", "http://localhost:8001")));

        FirebaseDatabase db = FirebaseConfig.initialize();
        // db may be null when Firebase credentials are not supplied (degraded mode).
        DatabaseReference sensorRef = db != null ? db.getReference(SENSOR_PATH) : null;
        if (sensorRef == null) {
            LOGGER.warning("Firebase is unavailable — sensor data will NOT be written to the database.");
        }

        AtomicReference<Double> previousLevelRef = new AtomicReference<>(null);

        scheduler = Executors.newSingleThreadScheduledExecutor();
        LOGGER.info("Virtual Sensor Simulation started (writing data every 5 seconds).");

        Runnable dataGenerator = () -> {
            try {
                double simulatedLevel = round(0.5 + (RANDOM.nextDouble() * 2.0));
                Double previousLevel = previousLevelRef.getAndSet(simulatedLevel);
                double rateOfChange = previousLevel == null ? 0.0 : round(simulatedLevel - previousLevel);

                String status;
                if (simulatedLevel >= ALERT_THRESHOLD) {
                    status = "ALERT";
                } else if (simulatedLevel >= CAUTION_THRESHOLD) {
                    status = "CAUTION";
                } else {
                    status = "SAFE";
                }

                RISK_ANALYZER.analyze(simulatedLevel, rateOfChange)
                        .thenAccept(risk -> {
                            long timestamp = System.currentTimeMillis();
                            Map<String, Object> sensorData = new HashMap<>();

                            sensorData.put("timestamp", timestamp);
                            sensorData.put("waterLevel", simulatedLevel);
                            sensorData.put("rateOfChange", rateOfChange);
                            sensorData.put("floodProbability", round(risk.floodProbability()));
                            sensorData.put("predictedLevel", round(risk.predictedLevel()));
                            sensorData.put("classicalRiskScore", round(risk.classicalRiskScore()));
                            sensorData.put("quantumRiskScore", round(risk.quantumRiskScore()));
                            sensorData.put("hybridRiskScore", round(risk.hybridRiskScore()));
                            sensorData.put("quantumAmplification", round(risk.quantumAmplification()));
                            sensorData.put("classicalLatencyMs", risk.classicalLatencyMs());
                            sensorData.put("quantumLatencyMs", risk.quantumLatencyMs());
                            sensorData.put("totalLatencyMs", risk.totalLatencyMs());
                            sensorData.put("rollingAverage", round(risk.rollingAverage()));
                            sensorData.put("drift", round(risk.drift()));
                            sensorData.put("driftAlert", risk.driftAlert());
                            sensorData.put("classicalWeightUsed", round(risk.classicalWeightUsed()));
                            sensorData.put("quantumWeightUsed", round(risk.quantumWeightUsed()));

                            // Backward-compatible fields retained to avoid breaking current consumers.
                            sensorData.put("level_m", simulatedLevel);
                            sensorData.put("status", status);

                            if (sensorRef != null) {
                                sensorRef.setValue(sensorData, (error, reference) -> {
                                    if (error != null) {
                                        LOGGER.log(Level.SEVERE,
                                                "Failed to write sensor payload to Firebase: {0}",
                                                error.getMessage());
                                    }
                                });
                            }

                            String currentTime = TIME_FORMAT.format(new java.util.Date(timestamp));
                            LOGGER.info(String.format(
                                    "Pushed: [%s] Level: %.2f m | Rate: %.2f | P(flood): %.2f | Predicted: %.2f | Classical: %.2f | Quantum: %.2f | Hybrid: %.2f | Amp: %+.3f | Drift: %+.3f%s | Latency: %dms | Status: %s",
                                    currentTime,
                                    simulatedLevel,
                                    rateOfChange,
                                    risk.floodProbability(),
                                    risk.predictedLevel(),
                                    risk.classicalRiskScore(),
                                    risk.quantumRiskScore(),
                                    risk.hybridRiskScore(),
                                    risk.quantumAmplification(),
                                    risk.drift(),
                                    risk.driftAlert() ? " [DRIFT ALERT]" : "",
                                    risk.totalLatencyMs(),
                                    status));
                        })
                        .exceptionally(throwable -> {
                            LOGGER.log(Level.SEVERE, "Unexpected error while processing risk analysis pipeline.", throwable);
                            return null;
                        });

            } catch (Exception e) {
                LOGGER.log(Level.SEVERE, "Error while pushing virtual sensor data.", e);
            }
        };

        scheduler.scheduleAtFixedRate(dataGenerator, 0, 5, TimeUnit.SECONDS);
    }

    public static void stopSimulation() {
        if (scheduler != null && !scheduler.isShutdown()) {
            scheduler.shutdownNow();
            LOGGER.info("Virtual Sensor Simulation stopped.");
        }
    }

    private static double round(double value) {
        return Math.round(value * 100.0) / 100.0;
    }
}
