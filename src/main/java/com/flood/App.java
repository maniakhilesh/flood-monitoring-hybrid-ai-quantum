package com.flood;

import java.io.IOException;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.logging.Level;
import java.util.logging.Logger;

public class App {
    private static final Logger LOGGER = Logger.getLogger(App.class.getName());

    public static void main(String[] args) {
        CountDownLatch shutdownLatch = new CountDownLatch(1);
        AtomicBoolean shutdownRequested = new AtomicBoolean(false);

        MetricsServer metricsServer;
        try {
            metricsServer = new MetricsServer();
            metricsServer.start();
        } catch (IOException e) {
            LOGGER.log(Level.SEVERE, "Failed to start MetricsServer — continuing without metrics endpoint.", e);
            metricsServer = null;
        }

        final MetricsServer finalMetricsServer = metricsServer;

        Runtime.getRuntime().addShutdownHook(new Thread(() -> {
            if (shutdownRequested.compareAndSet(false, true)) {
                LOGGER.info("Shutdown requested. Stopping flood monitoring services...");
                VirtualSensor.stopSimulation();
                if (finalMetricsServer != null) finalMetricsServer.stop();
                shutdownLatch.countDown();
            }
        }, "shutdown-hook"));

        try {
            LOGGER.info("Starting Flood Monitoring Services...");
            VirtualSensor.startSimulation();
            AlertProcessor.startMonitoring();
            shutdownLatch.await();
        } catch (IOException e) {
            LOGGER.log(Level.SEVERE, "Critical error while initializing Firebase services.", e);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            LOGGER.warning("Application interrupted.");
        }
    }
}