from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LinearRegression


FEATURE_COLUMNS = ["waterLevel", "rateOfChange"]


@dataclass(frozen=True)
class PredictionResult:
    flood_probability: float
    predicted_level: float


class ClassicalFloodModel:
    """Classical ML model container for Phase 1 predictions.

    This class is intentionally clean and retrain-friendly so that future
    datasets and quantum-assisted feature pipelines can be added without
    changing API contracts.
    """

    def __init__(self) -> None:
        self._classifier = RandomForestClassifier(n_estimators=120, random_state=42)
        self._regressor = LinearRegression()
        self._is_trained = False

    def train(self, training_frame: Optional[pd.DataFrame] = None) -> None:
        """Train both classifier and regressor using a provided or dummy dataset."""
        dataset = training_frame if training_frame is not None else _build_dummy_dataset()

        feature_matrix = dataset[FEATURE_COLUMNS]
        flood_target = dataset["floodLabel"]
        next_level_target = dataset["nextHourLevel"]

        self._classifier.fit(feature_matrix, flood_target)
        self._regressor.fit(feature_matrix, next_level_target)
        self._is_trained = True

    def predict(self, water_level: float, rate_of_change: float) -> PredictionResult:
        """Return flood probability and next-hour level prediction."""
        if not self._is_trained:
            raise RuntimeError("Model must be trained before prediction.")

        sample = pd.DataFrame(
            [[float(water_level), float(rate_of_change)]],
            columns=FEATURE_COLUMNS,
        )

        class_probabilities = self._classifier.predict_proba(sample)[0]
        flood_probability = float(class_probabilities[1])
        predicted_level = float(self._regressor.predict(sample)[0])

        return PredictionResult(
            flood_probability=_clamp(flood_probability, 0.0, 1.0),
            predicted_level=max(predicted_level, 0.0),
        )


def train() -> ClassicalFloodModel:
    """Factory-style train function used by the API startup path."""
    model = ClassicalFloodModel()
    model.train()
    return model


def predict(model: ClassicalFloodModel, level: float, rate: float) -> PredictionResult:
    """Functional prediction wrapper for API/runtime integration."""
    return model.predict(level, rate)


def _build_dummy_dataset() -> pd.DataFrame:
    """Small starter dataset for Phase 1; replace with real data in later phases."""
    rows = [
        (0.4, -0.02, 0, 0.35),
        (0.6, 0.01, 0, 0.62),
        (0.9, 0.03, 0, 1.02),
        (1.1, 0.02, 0, 1.2),
        (1.3, 0.06, 0, 1.5),
        (1.5, 0.08, 1, 1.8),
        (1.7, 0.1, 1, 2.05),
        (1.9, 0.12, 1, 2.28),
        (2.1, 0.15, 1, 2.55),
        (2.3, 0.18, 1, 2.8),
        (1.8, -0.03, 1, 1.65),
        (1.2, -0.05, 0, 1.05),
    ]

    frame = pd.DataFrame(rows, columns=["waterLevel", "rateOfChange", "floodLabel", "nextHourLevel"])

    # Mild synthetic expansion keeps the model stable for demo traffic.
    jitter = np.random.default_rng(seed=42).normal(loc=0.0, scale=0.015, size=(len(frame), 2))
    augmented = frame.copy()
    augmented[["waterLevel", "rateOfChange"]] = augmented[["waterLevel", "rateOfChange"]] + jitter
    augmented["nextHourLevel"] = augmented["nextHourLevel"] + jitter[:, 0]

    return pd.concat([frame, augmented], ignore_index=True)


def _clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(value, upper))
