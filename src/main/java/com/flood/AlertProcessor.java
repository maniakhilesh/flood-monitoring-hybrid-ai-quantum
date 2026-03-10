package com.flood;

import java.io.IOException;
import java.time.Instant;
import java.time.ZoneId;
import java.time.format.DateTimeFormatter;
import java.util.Map;
import java.util.logging.Level;
import java.util.logging.Logger;

import com.google.firebase.database.DataSnapshot;
import com.google.firebase.database.DatabaseError;
import com.google.firebase.database.DatabaseReference;
import com.google.firebase.database.FirebaseDatabase;
import com.google.firebase.database.GenericTypeIndicator;
import com.google.firebase.database.ValueEventListener;

public class AlertProcessor {

    private static final Logger LOGGER = Logger.getLogger(AlertProcessor.class.getName());
    static final double ALERT_THRESHOLD = 2.0;
    static final double APPROACHING_ALERT_THRESHOLD = 1.8;
    private static final String SENSOR_PATH = "sensors/S001/latest";
    private static final DateTimeFormatter TIME_FORMATTER = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss z");

    public static void startMonitoring() throws IOException {
        FirebaseDatabase db = FirebaseConfig.initialize();
        if (db == null) {
            LOGGER.warning("Firebase is unavailable — AlertProcessor will not monitor sensor data.");
            return;
        }
        DatabaseReference sensorRef = db.getReference(SENSOR_PATH);

        LOGGER.info("Alert Processor started (listening for real-time changes).");

        sensorRef.addValueEventListener(new ValueEventListener() {
            @Override
            public void onDataChange(DataSnapshot dataSnapshot) {
                try {
                    Map<String, Object> data = dataSnapshot.getValue(new GenericTypeIndicator<Map<String, Object>>() {
                    });
                    if (data == null) {
                        return;
                    }

                    Double level = resolveWaterLevel(data);
                    Long timestamp = parseLong(data.get("timestamp"));
                    if (level == null || timestamp == null) {
                        return;
                    }

                    String time = Instant.ofEpochMilli(timestamp)
                            .atZone(ZoneId.systemDefault())
                            .format(TIME_FORMATTER);

                    if (isAlertLevel(level)) {
                        LOGGER.severe(String.format("🚨 CRITICAL ALERT TRIGGERED! 🚨 | Level %.2f m at %s", level, time));
                        LOGGER.warning("ACTION: Initiating SMS/Email alert sequence...");
                    } else if (isApproachingAlertLevel(level)) {
                        LOGGER.warning(String.format("STATUS: Level %.2f m. Approaching ALERT threshold.", level));
                    }
                } catch (Exception e) {
                    LOGGER.log(Level.SEVERE, "Error while processing sensor data.", e);
                }
            }

            @Override
            public void onCancelled(DatabaseError databaseError) {
                LOGGER.log(Level.SEVERE, "Firebase listener cancelled: {0}", databaseError.getMessage());
            }
        });
    }

    static boolean isAlertLevel(double level) {
        return level >= ALERT_THRESHOLD;
    }

    static boolean isApproachingAlertLevel(double level) {
        return level >= APPROACHING_ALERT_THRESHOLD && level < ALERT_THRESHOLD;
    }

    private static Double parseDouble(Object value) {
        if (value instanceof Number number) {
            return number.doubleValue();
        }
        return null;
    }

    private static Double resolveWaterLevel(Map<String, Object> data) {
        Double waterLevel = parseDouble(data.get("waterLevel"));
        if (waterLevel != null) {
            return waterLevel;
        }
        return parseDouble(data.get("level_m"));
    }

    private static Long parseLong(Object value) {
        if (value instanceof Number number) {
            return number.longValue();
        }
        return null;
    }
}