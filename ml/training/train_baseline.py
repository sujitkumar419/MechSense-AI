from pathlib import Path

import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    classification_report,
    confusion_matrix,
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

    print()
    print("THRESHOLD ANALYSIS")
    print("-" * 40)

    for threshold in [0.3, 0.4, 0.5, 0.6, 0.7]:
        threshold_predictions = (
            probabilities >= threshold
        ).astype(int)

        tn, fp, fn, tp = confusion_matrix(
            y_test, threshold_predictions
        ).ravel()

        print(f"\nThreshold: {threshold}")
        print(f"TN: {tn} | FP: {fp} | FN: {fn} | TP: {tp}")
        print(
            "Precision:",
            round(precision_score(
                y_test, threshold_predictions, zero_division=0
            ), 4)
        )
        print(
            "Recall:",
            round(recall_score(
                y_test, threshold_predictions, zero_division=0
            ), 4)
        )
        print(
            "F1:",
            round(f1_score(
                y_test, threshold_predictions, zero_division=0
            ), 4)
        )
    cm = confusion_matrix(y_test, predictions)
    tn, fp, fn, tp = cm.ravel()

    false_alarm_rate = fp / (fp + tn)
    missed_failure_rate = fn / (fn + tp)
    report = classification_report(y_test, predictions, zero_division=0)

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

    print()
    print("CONFUSION MATRIX")
    print("[[TN, FP], [FN, TP]]")
    print(cm)
    print()
    print("ERROR ANALYSIS")
    print("False Positives:", fp)
    print("False Negatives:", fn)
    print("False Alarm Rate:", round(false_alarm_rate, 4))
    print("Missed Failure Rate:", round(missed_failure_rate, 4))
    print()
    print("CLASSIFICATION REPORT")
    print(report)

    for metric, value in metrics.items():
        print(f"{metric}: {value:.4f}")

    print("Model saved:", MODEL_PATH)

    return model, metrics


if __name__ == "__main__":
    train_baseline()
