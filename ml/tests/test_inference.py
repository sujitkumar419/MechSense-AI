import pytest

from src.failure_prediction.inference import FailurePredictor


@pytest.fixture(scope="module")
def predictor():
    return FailurePredictor()


@pytest.fixture
def valid_readings():
    return {
        "Type": "M",
        "Air temperature [K]": 298.1,
        "Process temperature [K]": 308.6,
        "Rotational speed [rpm]": 1500,
        "Torque [Nm]": 40.0,
        "Tool wear [min]": 100,
    }


def test_model_loads_successfully(predictor):
    assert predictor.model is not None
    assert 0 <= predictor.threshold <= 1


def test_valid_sensor_readings_return_prediction(predictor, valid_readings):
    result = predictor.predict(valid_readings)

    assert result["prediction"] in (0, 1)
    assert 0 <= result["failure_probability"] <= 1
    assert result["threshold"] == predictor.threshold
    assert result["status"] in ("normal", "warning")


def test_missing_features_are_rejected(predictor, valid_readings):
    valid_readings.pop("Torque [Nm]")

    with pytest.raises(ValueError, match="Missing features"):
        predictor.predict(valid_readings)


def test_invalid_numerical_value_is_rejected(predictor, valid_readings):
    valid_readings["Torque [Nm]"] = "invalid"

    with pytest.raises(TypeError):
        predictor.predict(valid_readings)


def test_non_finite_value_is_rejected(predictor, valid_readings):
    valid_readings["Torque [Nm]"] = float("nan")

    with pytest.raises(ValueError, match="must be finite"):
        predictor.predict(valid_readings)