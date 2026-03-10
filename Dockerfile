# ── Stage 1: Build ────────────────────────────────────────────────────────────
FROM maven:3.9-eclipse-temurin-21 AS builder

WORKDIR /build
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*
# Cache dependency resolution layer separately from source compilation.
COPY pom.xml .
RUN mvn dependency:go-offline -q

COPY src ./src
RUN mvn package -DskipTests -q

# ── Stage 2: Runtime ──────────────────────────────────────────────────────────
FROM eclipse-temurin:21-jre-alpine AS runtime

WORKDIR /app

# Copy only the shaded fat JAR — no Maven, no sources in the runtime image.
COPY --from=builder /build/target/app.jar app.jar

# Metrics / health endpoint (see MetricsServer.java)
EXPOSE 8080

ENTRYPOINT ["java", "-jar", "app.jar"]
