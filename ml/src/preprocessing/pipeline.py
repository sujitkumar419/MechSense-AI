from sklearn.model_selection import train_test_split

from src.preprocessing.data_loader import load_dataset
from src.preprocessing.data_validator import validate_dataset
from src.preprocessing.feature_engineering import prepare_features


def build_preprocessing_pipeline(
    test_size: float = 0.2,
    random_state: int = 42,
):
    df = load_dataset()

    validation_report = validate_dataset(df)

    if not validation_report["is_valid"]:
        raise ValueError(
            f"Dataset validation failed: {validation_report}"
        )

    X, y, preprocessor = prepare_features(df)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state,
        stratify=y,
    )

    X_train_transformed = preprocessor.fit_transform(X_train)
    X_test_transformed = preprocessor.transform(X_test)

    return {
        "preprocessor": preprocessor,
        "X_train": X_train_transformed,
        "X_test": X_test_transformed,
        "y_train": y_train,
        "y_test": y_test,
        "validation_report": validation_report,
        "feature_names": preprocessor.get_feature_names_out().tolist(),
    }
