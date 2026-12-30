import json
from pathlib import Path

import joblib
from sklearn.ensemble import IsolationForest
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer

from ml.src.preprocessing.data_loader import load_dataset
from ml.src.preprocessing.feature_engineering import (
    CATEGORICAL_FEATURES,
    NUMERICAL_FEATURES,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    PROJECT_ROOT
    / "ml"
    / "saved_models"
    / "isolation_forest.joblib"
)

METADATA_PATH = MODEL_PATH.with_name(
    "isolation_forest_metadata.json"
)

CONTAMINATION = 0.03
RANDOM_STATE = 42


def train_anomaly_detector():
    df = load_dataset()

    X = df[CATEGORICAL_FEATURES + NUMERICAL_FEATURES].copy()

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                CATEGORICAL_FEATURES,
            ),
            (
                "numerical",
                StandardScaler(),
                NUMERICAL_FEATURES,
            ),
        ]
    )

    model = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            (
                "detector",
                IsolationForest(
                    n_estimators=200,
                    contamination=CONTAMINATION,
                    random_state=RANDOM_STATE,
                    n_jobs=-1,
                ),
            ),
        ]
    )

    model.fit(X)

    predictions = model.predict(X)
    anomaly_count = int((predictions == -1).sum())

    metadata = {
        "algorithm": "IsolationForest",
        "contamination": CONTAMINATION,
        "random_state": RANDOM_STATE,
        "training_records": len(X),
        "anomaly_count": anomaly_count,
        "anomaly_ratio": anomaly_count / len(X),
        "features": CATEGORICAL_FEATURES + NUMERICAL_FEATURES,
    }

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    with METADATA_PATH.open("w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4)

    print("ISOLATION FOREST ANOMALY DETECTOR")
    print("-" * 40)
    print("Training records:", len(X))
    print("Anomalies detected:", anomaly_count)
    print("Anomaly ratio:", round(anomaly_count / len(X), 4))
    print("Contamination:", CONTAMINATION)
    print("Model saved:", MODEL_PATH)
    print("Metadata saved:", METADATA_PATH)

    return model, metadata


if __name__ == "__main__":
    train_anomaly_detector()