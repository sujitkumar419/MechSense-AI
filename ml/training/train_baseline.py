from pathlib import Path

import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from ml.src.preprocessing.data_loader import load_dataset
from ml.src.preprocessing.data_validator import validate_dataset
from ml.src.preprocessing.feature_engineering import (
    prepare_features,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = (
    PROJECT_ROOT
    / "ml"
    / "saved_models"
    / "logistic_regression_baseline.joblib"
)


def train_baseline():
    df = load_dataset()

    validation_report = validate_dataset(df)

    if not validation_report["is_valid"]:
        raise ValueError("Dataset validation failed.")

    X, y, preprocessor = prepare_features(df)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    model = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            (
                "classifier",
                LogisticRegression(
                    class_weight="balanced",
                    max_iter=1000,
                    random_state=42,
                ),
            ),
        ]
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    probabilities = model.predict_proba(X_test)[:, 1]

    metrics = {
        "precision": precision_score(
            y_test, predictions, zero_division=0
        ),
        "recall": recall_score(
            y_test, predictions, zero_division=0
        ),
        "f1_score": f1_score(
            y_test, predictions, zero_division=0
        ),
        "pr_auc": average_precision_score(
            y_test, probabilities
        ),
    }

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    print("LOGISTIC REGRESSION BASELINE")
    print("-" * 40)
    print("Training records:", len(X_train))
    print("Testing records:", len(X_test))

    for metric, value in metrics.items():
        print(f"{metric}: {value:.4f}")

    print("Model saved:", MODEL_PATH)

    return model, metrics


if __name__ == "__main__":
    train_baseline()
