from src.preprocessing.data_loader import load_dataset
from src.preprocessing.data_validator import validate_dataset
from src.preprocessing.feature_engineering import prepare_features
from src.preprocessing.pipeline import build_preprocessing_pipeline


def test_dataset_loading():
    df = load_dataset()
    assert df.shape == (10000, 14)


def test_dataset_validation():
    df = load_dataset()
    report = validate_dataset(df)

    assert report["is_valid"] is True
    assert report["missing_values"] == 0
    assert report["duplicate_rows"] == 0


def test_feature_engineering():
    df = load_dataset()
    X, y, preprocessor = prepare_features(df)

    assert X.shape == (10000, 6)
    assert len(y) == 10000
    assert preprocessor is not None


def test_preprocessing_pipeline():
    result = build_preprocessing_pipeline()

    assert result["X_train"].shape == (8000, 8)
    assert result["X_test"].shape == (2000, 8)
    assert result["validation_report"]["is_valid"] is True
    assert len(result["feature_names"]) == 8
