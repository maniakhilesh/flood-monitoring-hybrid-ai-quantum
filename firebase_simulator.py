import json
import logging
import math
import os
import random
import time
from collections import deque
from dataclasses import dataclass

import firebase_admin
from firebase_admin import credentials, db


LOGGER = logging.getLogger("firebase_simulator")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)


WRITE_INTERVAL_SECONDS = 5
TARGET_PATH = "sensors/S001/latest"
ENV_FILE = ".env"


@dataclass
class HydroState:
    cycle: int = 0
    water_level_m: float = 0.75
    rainfall_mm_per_hr: float = 0.0
    rainfall_smoothed_mm_per_hr: float = 0.0
    previous_water_level_m: float = 0.75


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(value, high))


def sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))


def read_env_file() -> dict[str, str]:
    values: dict[str, str] = {}
    if not os.path.exists(ENV_FILE):
        return values

    with open(ENV_FILE, "r", encoding="utf-8") as env_file:
        for raw_line in env_file:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()

    return values


def get_env_value(*keys: str) -> str | None:
    env_file_values = read_env_file()
    for key in keys:
        value = os.getenv(key)
        if value:
            return value

        file_value = env_file_values.get(key)
        if file_value:
            return file_value

    return None


def find_service_account_path() -> str | None:
    candidates = [
        "serviceAccountKey.json",
        os.path.join("src", "main", "resources", "serviceAccountKey.json"),
    ]
    for candidate in candidates:
        if os.path.exists(candidate):
            return candidate
    return None


def init_firebase() -> db.Reference:
    database_url = get_env_value("VITE_FIREBASE_DATABASE_URL", "FIREBASE_DATABASE_URL")
    if not database_url:
        raise RuntimeError("Missing VITE_FIREBASE_DATABASE_URL or FIREBASE_DATABASE_URL environment variable")

    credential = None
    service_account_json = get_env_value("FIREBASE_SERVICE_ACCOUNT_JSON")
    service_account_path = find_service_account_path()

    if service_account_json:
        parsed = json.loads(service_account_json)
        credential = credentials.Certificate(parsed)
    elif service_account_path:
        credential = credentials.Certificate(service_account_path)
    else:
        credential = credentials.ApplicationDefault()

    if not firebase_admin._apps:
        firebase_admin.initialize_app(
            credential,
            {
                "databaseURL": database_url,
            },
        )

    LOGGER.info("Firebase initialized for %s", database_url)
    return db.reference(TARGET_PATH)


def seasonal_component(cycle: int) -> float:
    period = 144.0
    angle = (2.0 * math.pi * (cycle % period)) / period
    return 0.8 + 0.7 * (math.sin(angle - 0.9) + 1.0)


def monsoon_spike(cycle: int) -> float:
    if cycle % 18 == 0:
        return random.uniform(3.5, 7.0)
    if cycle % 18 in (1, 2):
        return random.uniform(1.2, 2.8)
    return 0.0


def rainfall_burst(cycle: int) -> float:
    burst_base = 0.0
    if random.random() < 0.15:
        burst_base = random.uniform(0.8, 2.4)

    if 40 <= (cycle % 100) <= 66:
        burst_base += random.uniform(0.2, 1.0)

    return burst_base


def update_hydrology(state: HydroState) -> None:
    state.cycle += 1
    state.previous_water_level_m = state.water_level_m

    seasonal = seasonal_component(state.cycle)
    monsoon = monsoon_spike(state.cycle)
    burst = rainfall_burst(state.cycle)
    noise = random.gauss(0.0, 0.25)

    raw_rainfall = clamp(seasonal + monsoon + burst + noise, 0.0, 14.0)

    alpha = 0.35
    state.rainfall_smoothed_mm_per_hr = (
        alpha * raw_rainfall + (1.0 - alpha) * state.rainfall_smoothed_mm_per_hr
    )
    state.rainfall_mm_per_hr = raw_rainfall

    inflow = state.rainfall_smoothed_mm_per_hr * 0.021

    if state.rainfall_smoothed_mm_per_hr > 0.8:
        drainage = 0.005 + 0.01 * sigmoid(-(state.water_level_m - 1.6))
    else:
        drainage = 0.015 + 0.023 * sigmoid(state.water_level_m - 0.7)

    turbulence = random.gauss(0.0, 0.006)
    delta_level = inflow - drainage + turbulence
    state.water_level_m = clamp(state.water_level_m + delta_level, 0.35, 5.0)


def compute_status(level_m: float) -> str:
    if level_m < 1.2:
        return "SAFE"
    if level_m <= 2.5:
        return "WARNING"
    return "DANGER"


def build_payload(state: HydroState, rolling_window: deque[float]) -> dict:
    level = state.water_level_m
    rate_of_change = (state.water_level_m - state.previous_water_level_m) / WRITE_INTERVAL_SECONDS

    trend_term = clamp(rate_of_change * 7.0, -1.0, 1.0)
    probability_core = (
        1.15 * sigmoid((level - 1.7) * 2.05)
        + 0.22 * sigmoid((state.rainfall_smoothed_mm_per_hr - 2.4) * 1.2)
        + 0.16 * max(0.0, trend_term)
    )
    flood_probability = clamp(probability_core - 0.14, 0.0, 1.0)

    predicted_level = clamp(
        level + (state.rainfall_smoothed_mm_per_hr * 0.038) + (rate_of_change * WRITE_INTERVAL_SECONDS * 0.55),
        0.3,
        5.5,
    )

    classical_latency_ms = int(clamp(random.gauss(24, 4), 12, 45))
    quantum_latency_ms = int(clamp(random.gauss(42, 9), 20, 95))

    classical_risk = clamp(
        0.68 * flood_probability + 0.22 * sigmoid((predicted_level - 2.0) * 1.5),
        0.0,
        1.0,
    )

    quantum_risk = clamp(
        classical_risk
        + 0.07 * math.sin(state.cycle / 6.0)
        + 0.06 * max(0.0, trend_term)
        + random.gauss(0.0, 0.018),
        0.0,
        1.0,
    )

    drift_baseline = (
        sum(rolling_window) / len(rolling_window)
        if len(rolling_window) > 0
        else classical_risk
    )
    drift_seed = quantum_risk - drift_baseline

    classical_weight = 0.62
    quantum_weight = 0.38
    if abs(drift_seed) > 0.18:
        classical_weight = 0.52
        quantum_weight = 0.48
    if quantum_latency_ms > 70:
        classical_weight += 0.1
        quantum_weight -= 0.1

    weight_sum = classical_weight + quantum_weight
    classical_weight_used = classical_weight / weight_sum
    quantum_weight_used = quantum_weight / weight_sum

    hybrid_risk = clamp(
        classical_weight_used * classical_risk + quantum_weight_used * quantum_risk,
        0.0,
        1.0,
    )
    quantum_amplification = quantum_risk - classical_risk

    rolling_window.append(hybrid_risk)
    rolling_average = sum(rolling_window) / len(rolling_window)
    drift = hybrid_risk - rolling_average
    drift_alert = abs(drift) > 0.15

    payload = {
        "level_m": round(level, 3),
        "status": compute_status(level),
        "floodProbability": round(flood_probability, 4),
        "predictedLevel": round(predicted_level, 3),
        "hybridRiskScore": round(hybrid_risk, 4),
        "quantumAmplification": round(quantum_amplification, 4),
        "classicalRiskScore": round(classical_risk, 4),
        "quantumRiskScore": round(quantum_risk, 4),
        "rollingAverage": round(rolling_average, 4),
        "rateOfChange": round(rate_of_change, 5),
        "drift": round(drift, 4),
        "driftAlert": drift_alert,
        "classicalLatencyMs": classical_latency_ms,
        "quantumLatencyMs": quantum_latency_ms,
        "classicalWeightUsed": round(classical_weight_used, 4),
        "quantumWeightUsed": round(quantum_weight_used, 4),
        "timestamp": int(time.time() * 1000),
    }
    return payload


def run() -> None:
    random.seed()
    ref = init_firebase()

    state = HydroState()
    rolling_window: deque[float] = deque(maxlen=20)

    LOGGER.info("Starting hydrological simulator. Writing to %s every %ss", TARGET_PATH, WRITE_INTERVAL_SECONDS)
    while True:
        update_hydrology(state)
        payload = build_payload(state, rolling_window)

        try:
            ref.set(payload)
            LOGGER.info("Updated flood simulation: %s", payload)
        except Exception:
            LOGGER.exception("Failed to write payload to Firebase")

        time.sleep(WRITE_INTERVAL_SECONDS)


if __name__ == "__main__":
    run()