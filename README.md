# Hybrid Flood Intelligence Platform

> **Production-grade flood monitoring system combining Classical ML, Qiskit Aer quantum circuits, adaptive risk aggregation, and real-time drift monitoring.**  
> Architecture mirrors real-world financial risk engines and climate modelling systems.

---

## Architecture Overview

The system is composed of four independently deployable layers:

| Layer | Technology | Responsibility |
|---|---|---|
| **Virtual Sensor** | Java 21 | Generates sensor readings, orchestrates the analysis pipeline, writes to Firebase |
| **Classical ML Service** | FastAPI + scikit-learn | Predicts flood probability and next-hour water level |
| **Quantum Risk Service** | FastAPI + Qiskit Aer | Encodes ML outputs as qubit rotation angles, returns P(|11⟩) as quantum risk score |
| **React Dashboard** | React 18 + TypeScript | Real-time observability UI with gauges, latency panel, amplification indicator, drift monitor |

---

## System Diagram

```
┌──────────────────────────────────────────────────────────────────────────┐
│                          Java Backend (VirtualSensor)                    │
│                                                                          │
│  SensorReading                                                           │
│      │                                                                   │
│      ▼                                                                   │
│  ClassicalRiskAnalyzer ──HTTP──► Classical ML Service (/predict)         │
│      │   classicalRiskScore                                              │
│      │   classicalLatencyMs                                              │
│      │                                                                   │
│      ▼                                                                   │
│  QuantumRiskAnalyzer  ──HTTP──► Quantum Risk Service (/quantum-risk)     │
│      │   quantumRiskScore                                                │
│      │   quantumLatencyMs                                                │
│      │                                                                   │
│      ▼                                                                   │
│  HybridRiskAggregator                                                    │
│  (adaptive weights: drift-aware, latency-penalised)                      │
│      │   hybridRiskScore                                                 │
│      │   classicalWeightUsed / quantumWeightUsed                        │
│      │                                                                   │
│      ▼                                                                   │
│  DriftMonitor                                                            │
│  (rolling window N=20, threshold |Δ|>0.15)                               │
│      │   rollingAverage / drift / driftAlert                            │
│      │                                                                   │
│      ▼                                                 ▼                 │
│  Firebase RTDB ◄────────────────────────────  MetricsServer (:8080)      │
│                                                GET /metrics              │
│      │                                         GET /health               │
│      ▼                                                                   │
│  React Dashboard                                                         │
└──────────────────────────────────────────────────────────────────────────┘
```

---

## Data Flow

1. `VirtualSensor` generates a `SensorReading` (waterLevel, rateOfChange) every 5 seconds.
2. `ClassicalRiskAnalyzer` calls the ML service to get `floodProbability` and `predictedLevel`.
3. `QuantumRiskAnalyzer` calls the quantum service with ML outputs, receiving `quantumRiskScore`.
4. `HybridRiskAggregator.aggregate()` blends scores using the adaptive weighting policy (see below).
5. `DriftMonitor` records the hybrid score into a circular buffer of N=20 and computes rolling drift.
6. A `RiskAnalysis` record (14 fields) is written to Firebase RTDB under `sensors/S001/latest`.
7. The React dashboard subscribes to that path via Firebase Realtime SDK and renders all metrics.
8. `MetricsServer` exposes `GET /metrics` for infrastructure monitoring.

---

## Hybrid Risk Formula

```
hybridRiskScore = (classicalWeight × classicalRiskScore)
                + (quantumWeight   × quantumRiskScore)

quantumAmplification = hybridRiskScore − classicalRiskScore
```

Both weights are normalised to sum to 1 after all adjustments (see Adaptive Weighting below).

---

## Adaptive Weighting Logic

The aggregator applies weighting rules in priority order:

```
Step 1 — Defaults
   classicalWeight = 0.6
   quantumWeight   = 0.4

Step 2 — Drift adjustment  (if |lastDrift| > 0.2)
   quantumWeight   = 0.7    # Elevated drift → trust quantum signal more
   classicalWeight = 0.3

Step 3 — Latency penalty   (if quantumLatencyMs > 300)
   quantumWeight  -= 0.2    # Slow quantum → reduce its influence
   classicalWeight+= 0.2

Step 4 — Clamp to [0, 1]
Step 5 — Normalise so classicalWeight + quantumWeight = 1.0
```

The applied weights are stored in `classicalWeightUsed` and `quantumWeightUsed` and written to Firebase so the dashboard can surface them in real time.

---

## Drift Monitoring

`DriftMonitor` maintains a thread-safe circular buffer (Java `ArrayDeque`, capacity 20):

```
rollingAverage = mean(last 20 hybridRiskScores)
drift          = currentHybridRiskScore − rollingAverage
driftAlert     = |drift| > 0.15
```

Design decisions:
- **No static state** — `DriftMonitor` is a plain object injected into `QuantumRiskAnalyzer`.
- **`synchronized` methods** — safe for concurrent sensor ticks.
- **`getLastDrift()`** — exposes the most recent drift *before* the new sample is ingested, enabling the adaptive weighting policy to read current drift without a circular dependency.

---

## Observability & Metrics

### `GET /metrics` (port 8080)

```json
{
  "avg_classical_latency_ms": 42.1,
  "avg_quantum_latency_ms": 187.4,
  "avg_total_latency_ms": 231.7,
  "drift_rate": 0.05,
  "hybrid_variance": 0.0023,
  "circuit_breaker_ml_open": false,
  "circuit_breaker_quantum_open": false
}
```

- Latency averages use `LongAdder` accumulators — low-contention under high tick frequency.
- `drift_rate` = fraction of samples that triggered `driftAlert`.
- `hybrid_variance` computed via **Welford's online algorithm** — O(1) memory, single-pass.

### Circuit Breaker

Each microservice client has a lightweight built-in circuit breaker:
- **3 consecutive failures** → circuit OPEN (calls short-circuited immediately)
- **10 seconds elapsed** → HALF-OPEN (one probe attempt)
- **Success** → circuit CLOSED

All state is held in `AtomicBoolean` / `AtomicInteger` — fully non-blocking.

### Fallback Behaviour

| Failure scenario | System response |
|---|---|
| ML service unreachable | Classical risk computed with deterministic fallback formula |
| Quantum service unreachable | Classical-only `RiskAnalysis` returned (quantum fields zeroed) |
| Both services down | Graceful degradation — sensor data still written to Firebase |

---

## Running with Docker

### Prerequisites

- Docker 24+
- `docker compose` plugin

### Setup

```bash
# Copy and fill in Firebase credentials
cp .env.example .env
# Edit .env — set FIREBASE_DATABASE_URL and FIREBASE_SERVICE_ACCOUNT_JSON
```

### Start all services

```bash
docker compose up --build
```

| Service | Port | Endpoint |
|---|---|---|
| Classical ML | `8000` | `POST /predict`, `GET /health` |
| Quantum Risk | `8001` | `POST /quantum-risk`, `GET /health` |
| Java Backend | `8080` | `GET /metrics`, `GET /health` |

### Health checks

Docker Compose waits for `/health` on both Python services before starting the Java backend (`depends_on: condition: service_healthy`).

### Build fat JAR manually

```bash
mvn package -DskipTests
# Produces target/app.jar (shaded fat JAR)
java -jar target/app.jar
```

---

## Production Considerations

| Concern | Implementation |
|---|---|
| **Secret management** | Firebase credentials injected via environment variables — never hardcoded |
| **Observability** | Structured `java.util.logging` throughout; `/metrics` endpoint for scraping |
| **Resilience** | Circuit breakers on both external services; graceful classical-only fallback |
| **Thread safety** | `DriftMonitor` synchronized; `MetricsCollector` uses lock-free `LongAdder` |
| **Immutability** | All data transfer objects are Java records (immutable by design) |
| **Container security** | Multi-stage Docker builds — runtime image contains only JRE + fat JAR |
| **Drift detection** | Rolling window flagging for anomaly alerting and adaptive weight adjustment |
| **Adaptive weighting** | Quantum contribution auto-penalised under high latency or low drift signal |


## Architecture

### Current (Phase 2 — Hybrid Classical–Quantum)

```
Java Sensor
  → ClassicalRiskAnalyzer  (ML microservice → flood probability + predicted level)
  → QuantumRiskAnalyzer    (quantum microservice → quantum risk score)
  → HybridRiskAggregator   (0.5 × classical + 0.5 × quantum → hybrid score)
  → Firebase Realtime Database
  → React Dashboard        (Classical | Quantum | Hybrid comparison)
```

### Quantum-Ready Target (Phase 3)

Advanced hybrid model with empirically-tuned asymmetric weights and a future `QuantumRiskAnalyzer` backed by a real quantum device.

---

## Hybrid Classical–Quantum Risk Modeling using local Qiskit Aer simulation

Phase 2 introduces a **quantum-assisted risk score** computed entirely locally using the [Qiskit Aer](https://qiskit.github.io/qiskit-aer/) statevector simulator — **no IBM cloud token or remote backend required**.

### Quantum Circuit Design

A 2-qubit amplitude-encoding circuit maps classical ML outputs to quantum rotation angles:

```
theta1 = floodProbability × π          (qubit 0 — encodes flood probability)
theta2 = normalizedPredictedLevel × π  (qubit 1 — encodes predicted level)

qc.ry(theta1, 0)
qc.ry(theta2, 1)
qc.cx(0, 1)           ← entanglement gate
qc.measure([0,1], [0,1])
```

**Why entanglement?** The CX gate means that when qubit 0 (flood probability) has high |1⟩ amplitude, it conditionally flips qubit 1. The probability of measuring |11⟩ therefore captures *joint* high-risk conditions — simultaneously elevated flood probability AND elevated predicted level — which a simple linear combination cannot express.

```
quantumRiskScore = P(|11⟩)  over 1024 shots  ∈ [0, 1]
```

### Hybrid Aggregation

```
hybridRiskScore = 0.5 × classicalRiskScore + 0.5 × quantumRiskScore
```

Weights are named constants in `HybridRiskAggregator.java` to support future empirical tuning.

### Graceful Fallback

If the quantum microservice is unavailable (timeout, network error, 5xx), `QuantumRiskAnalyzer` logs a warning and substitutes `classicalRiskScore` for `quantumRiskScore`, so the hybrid score equals the classical result. The sensor loop is never interrupted.

---

## Tech Stack

- **Backend:** Java 21, Maven, Firebase Admin SDK
- **Classical AI Microservice:** Python, FastAPI, scikit-learn, numpy, pandas
- **Quantum Microservice:** Python, FastAPI, Qiskit, Qiskit-Aer (local simulator)
- **Frontend:** React 19, Vite 6, Firebase JS SDK (modular), Tailwind CSS
- **Data Layer:** Firebase Realtime Database

## Environment Setup

Copy [.env.example](.env.example) to `.env.local` (or set env variables in your shell/CI).

### Frontend variables (Vite)

- `VITE_FIREBASE_API_KEY`
- `VITE_FIREBASE_AUTH_DOMAIN`
- `VITE_FIREBASE_DATABASE_URL`
- `VITE_FIREBASE_PROJECT_ID`
- `VITE_FIREBASE_STORAGE_BUCKET`
- `VITE_FIREBASE_MESSAGING_SENDER_ID`
- `VITE_FIREBASE_APP_ID`
- `VITE_FIREBASE_MEASUREMENT_ID` (optional)

### Backend variables (Firebase Admin)

- `FIREBASE_DATABASE_URL` (required)
- `FIREBASE_SERVICE_ACCOUNT_JSON` (optional if using ADC; required if ADC is not configured)
- `ML_SERVICE_URL` (optional, defaults to `http://localhost:8000`)
- `QUANTUM_SERVICE_URL` (optional, defaults to `http://localhost:8100`)

## Run Locally

### Frontend

1. `npm install`
2. `npm run dev`
3. Open `http://localhost:3000`

### Backend

1. Ensure Java 21+ and Maven are installed
2. Export backend env variables
3. Run `mvn exec:java`

### ML Service (Phase 1)

1. `cd ml-service`
2. `python -m venv .venv && source .venv/bin/activate` (Windows: `.venv\Scripts\activate`)
3. `pip install -r requirements.txt`
4. `uvicorn main:app --host 0.0.0.0 --port 8000`

Endpoint: `POST /predict` → `{ waterLevel, rateOfChange }` → `{ floodProbability, predictedLevel }`

### Quantum Service (Phase 2)

1. `cd quantum-service`
2. `python -m venv .venv && source .venv/bin/activate` (Windows: `.venv\Scripts\activate`)
3. `pip install -r requirements.txt`
4. `uvicorn main:app --host 0.0.0.0 --port 8100`

Endpoint: `POST /quantum-risk` → `{ floodProbability, predictedLevel }` → `{ quantumRiskScore }`

## Build & Test

- Frontend build: `npm run build`
- Backend package: `mvn -DskipTests package`
- Backend tests: `mvn test`
- Quantum service tests: `cd quantum-service && pytest`

## Firebase Data Schema (Phase 2)

Each sensor write includes:

| Field | Type | Description |
|---|---|---|
| `waterLevel` | float | Simulated water level in metres |
| `rateOfChange` | float | Level delta since previous cycle |
| `floodProbability` | float [0,1] | Classical ML flood probability |
| `predictedLevel` | float | Next-hour level prediction |
| `classicalRiskScore` | float [0,1] | `0.6 × P + 0.4 × normLevel` |
| `quantumRiskScore` | float [0,1] | P(&#124;11⟩) from Qiskit Aer circuit |
| `hybridRiskScore` | float [0,1] | `0.5 × classical + 0.5 × quantum` |
| `timestamp` | long | Epoch milliseconds |
| `status` | string | `SAFE` / `CAUTION` / `ALERT` |

## Security Best Practices

- Never commit service account files or `.env` files.
- Store secrets in CI/CD secret managers, not source control.
- Prefer **Application Default Credentials (ADC)** in cloud environments.
- Rotate service account keys regularly and scope IAM permissions minimally.
- Audit logs for alert failures and credential initialization issues.

## Notes

- The dashboard lazy-loads analytics/map views.
- `classicalRiskScore` formula: `0.6 × floodProbability + 0.4 × normalizedPredictedLevel`
- The Java `RiskAnalyzer` interface is the seam for future `QuantumRiskAnalyzer` variants backed by real quantum hardware.
