package com.flood;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.logging.Level;
import java.util.logging.Logger;

import com.google.auth.oauth2.GoogleCredentials;
import com.google.firebase.FirebaseApp;
import com.google.firebase.FirebaseOptions;
import com.google.firebase.database.FirebaseDatabase;

public class FirebaseConfig {

    private static final Logger LOGGER = Logger.getLogger(FirebaseConfig.class.getName());
    private static final String DATABASE_URL_ENV = "FIREBASE_DATABASE_URL";
    private static final String SERVICE_ACCOUNT_JSON_ENV = "FIREBASE_SERVICE_ACCOUNT_JSON";

    // null means Firebase is disabled (credentials not supplied).
    private static FirebaseDatabase database;
    private static boolean initialized = false;

    /**
     * Initialises Firebase and returns the database instance.
     *
     * <p>Returns {@code null} when {@code FIREBASE_DATABASE_URL} is absent or blank.
     * Callers must null-check the return value — the system runs in degraded mode
     * (no Firebase writes/reads) rather than crashing.
     */
    public static synchronized FirebaseDatabase initialize() throws IOException {
        if (initialized) {
            return database;
        }
        initialized = true;

        String databaseUrl = System.getenv(DATABASE_URL_ENV);
        if (databaseUrl == null || databaseUrl.isBlank()) {
            LOGGER.warning("FIREBASE_DATABASE_URL not set — Firebase is DISABLED. " +
                    "Risk analysis will run locally without writing to the database.");
            return null;
        }

        try {
            FirebaseOptions.Builder optionsBuilder = FirebaseOptions.builder()
                    .setDatabaseUrl(databaseUrl)
                    .setCredentials(buildCredentials());

            if (FirebaseApp.getApps().isEmpty()) {
                FirebaseApp.initializeApp(optionsBuilder.build());
                LOGGER.info("Firebase Admin SDK initialized. Database URL: " + databaseUrl);
            }

            database = FirebaseDatabase.getInstance();
        } catch (Exception e) {
            LOGGER.log(Level.SEVERE,
                    "Firebase initialisation failed — running without Firebase writes. Error: " + e.getMessage(), e);
            database = null;
        }
        return database;
    }

    private static GoogleCredentials buildCredentials() throws IOException {
        String serviceAccountJson = System.getenv(SERVICE_ACCOUNT_JSON_ENV);
        if (serviceAccountJson != null && !serviceAccountJson.isBlank()) {
            try (InputStream input = new ByteArrayInputStream(
                    serviceAccountJson.getBytes(StandardCharsets.UTF_8))) {
                return GoogleCredentials.fromStream(input);
            }
        }
        LOGGER.info("FIREBASE_SERVICE_ACCOUNT_JSON not set — using Application Default Credentials.");
        return GoogleCredentials.getApplicationDefault();
    }
}
