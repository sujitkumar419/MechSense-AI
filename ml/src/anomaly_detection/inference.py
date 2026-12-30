import math
import json
from pathlib import Path

import joblib
import pandas as pd

from src.preprocessing.feature_engineering import (
    CATEGORICAL_FEATURES,
    NUMERICAL_FEATURES,
)


ML_ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = ML_ROOT / "saved_models" / "isolation_forest.joblib"
METADATA_PATH = ML_ROOT / "saved_models" / "isolation_forest_metadata.json"

REQUIRED_FEATURES = CATEGORICAL_FEATURES + NUMERICAL_FEATURES


class AnomalyDetector:
    """Reusable inference interface for the Isolation Forest model."""

    def __init__(self, model_path=MODEL_PATH, metadata_path=METADATA_PATH):
        if not model_path.exists():
            raise FileNotFoundError(f"Model not found: {model_path}")

        if not metadata_path.exists():
            raise FileNotFoundError(f"Metadata not found: {metadata_path}")

        self.model = joblib.load(model_path)

        with metadata_path.open("r", encoding="utf-8") as file:
            self.metadata = json.load(file)

    def predict(self, sensor_readings):
        """Detect anomalous sensor readings."""

        if not isinstance(sensor_readings, dict):
            raise TypeError("Sensor readings must be a dictionary.")

        missing = set(REQUIRED_FEATURES) - set(sensor_readings)
        extra = set(sensor_readings) - set(REQUIRED_FEATURES)

        if missing:
            raise ValueError(f"Missing features: {sorted(missing)}")

        if extra:
            raise ValueError(f"Unexpected features: {sorted(extra)}")

        if not isinstance(sensor_readings["Type"], str):
            raise TypeError("Type must be a string.")

        if not sensor_readings["Type"].strip():
            raise ValueError("Type cannot be empty.")

        for feature in NUMERICAL_FEATURES:
            value = sensor_readings[feature]

            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"{feature} must be numeric.")

            if not math.isfinite(value):
                raise ValueError(f"{feature} must be finite.")

        input_data = pd.DataFrame(
            [sensor_readings],
            columns=REQUIRED_FEATURES,
        )

        prediction = int(self.model.predict(input_data)[0])
        anomaly_score = float(
            self.model.decision_function(input_data)[0]
        )

        is_anomaly = prediction == -1

        return {
            "anomaly_score": anomaly_score,
            "is_anomaly": is_anomaly,
            "status": "anomaly" if is_anomaly else "normal",
        }