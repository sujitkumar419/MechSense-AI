import json
import joblib
import pytest
from sklearn.pipeline import Pipeline

from training.train_xgboost import METADATA_PATH, MODEL_PATH, train_xgboost
from src.preprocessing.data_loader import load_dataset
from src.preprocessing.feature_engineering import (
    CATEGORICAL_FEATURES,
    NUMERICAL_FEATURES,
)


@pytest.fixture(scope="module")
def trained_xgboost():
    return train_xgboost()


def test_xgboost_training_returns_model_and_metrics(trained_xgboost):
    model, metrics = trained_xgboost

    assert isinstance(model, Pipeline)
    assert isinstance(metrics, dict)


def test_xgboost_metrics_are_valid(trained_xgboost):
    _, metrics = trained_xgboost

    expected_metrics = {
        "precision",
        "recall",
        "f1_score",
        "pr_auc",
    }

    assert expected_metrics.issubset(metrics.keys())

    for value in metrics.values():
        assert 0 <= value <= 1


def test_saved_xgboost_model_can_predict(trained_xgboost):
    assert MODEL_PATH.exists()

    loaded_model = joblib.load(MODEL_PATH)

    df = load_dataset()
    X = df[CATEGORICAL_FEATURES + NUMERICAL_FEATURES].head(5)

    predictions = loaded_model.predict(X)

    assert len(predictions) == 5
    assert set(predictions).issubset({0, 1})

def test_xgboost_metadata_is_saved(trained_xgboost):
    assert METADATA_PATH.exists()

    with METADATA_PATH.open("r", encoding="utf-8") as metadata_file:
        metadata = json.load(metadata_file)

    assert 0 <= metadata["threshold"] <= 1
    assert 0 <= metadata["validation_f1"] <= 1
    assert metadata["metrics"]["best_threshold"] == metadata["threshold"]
    assert metadata["metrics"]["validation_f1"] == metadata["validation_f1"]
