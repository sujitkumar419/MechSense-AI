from pathlib import Path

import joblib
from sklearn.compose import ColumnTransformer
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
from sklearn.preprocessing import OneHotEncoder
from xgboost import XGBClassifier

from ml.src.preprocessing.data_loader import load_dataset
from ml.src.preprocessing.data_validator import validate_dataset
from ml.src.preprocessing.feature_engineering import (
    CATEGORICAL_FEATURES,
    NUMERICAL_FEATURES,
    TARGET_COLUMN,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    PROJECT_ROOT
    / "ml"
    / "saved_models"
    / "xgboost_baseline.joblib"
)


def train_xgboost():
    df = load_dataset()

    validation_report = validate_dataset(df)

    if not validation_report["is_valid"]:
        raise ValueError("Dataset validation failed.")

    X = df[CATEGORICAL_FEATURES + NUMERICAL_FEATURES].copy()
    y = df[TARGET_COLUMN].copy()

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    negative_count = int((y_train == 0).sum())
    positive_count = int((y_train == 1).sum())

    scale_pos_weight = negative_count / positive_count

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                CATEGORICAL_FEATURES,
            ),
            (
                "numerical",
                "passthrough",
                NUMERICAL_FEATURES,
            ),
        ]
    )

    model = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            (
                "classifier",
                XGBClassifier(
                    n_estimators=300,
                    max_depth=4,
                    learning_rate=0.05,
                    subsample=0.8,
                    colsample_bytree=0.8,
                    scale_pos_weight=scale_pos_weight,
                    eval_metric="logloss",
                    random_state=42,
                    n_jobs=-1,
                ),
            ),
        ]
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    probabilities = model.predict_proba(X_test)[:, 1]

    cm = confusion_matrix(y_test, predictions)
    tn, fp, fn, tp = cm.ravel()

    false_alarm_rate = fp / (fp + tn)
    missed_failure_rate = fn / (fn + tp)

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

    report = classification_report(
        y_test,
        predictions,
        zero_division=0,
    )

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    print("XGBOOST BASELINE")
    print("-" * 40)
    print("Training records:", len(X_train))
    print("Testing records:", len(X_test))
    print("Negative training records:", negative_count)
    print("Positive training records:", positive_count)
    print("Scale positive weight:", round(scale_pos_weight, 4))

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
    train_xgboost()
