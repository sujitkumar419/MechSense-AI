import pytest

from src.anomaly_detection.inference import AnomalyDetector


@pytest.fixture(scope="module")
def detector():
    return AnomalyDetector()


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


def test_model_loads_successfully(detector):
    assert detector.model is not None
    assert detector.metadata["algorithm"] == "IsolationForest"


def test_valid_sensor_readings_return_anomaly_result(detector, valid_readings):
    result = detector.predict(valid_readings)

    assert isinstance(result["anomaly_score"], float)
    assert isinstance(result["is_anomaly"], bool)
    assert result["status"] in ("normal", "anomaly")
    assert result["is_anomaly"] == (result["status"] == "anomaly")


def test_missing_features_are_rejected(detector, valid_readings):
    valid_readings.pop("Torque [Nm]")

    with pytest.raises(ValueError, match="Missing features"):
        detector.predict(valid_readings)


def test_invalid_numerical_value_is_rejected(detector, valid_readings):
    valid_readings["Torque [Nm]"] = "invalid"

    with pytest.raises(TypeError):
        detector.predict(valid_readings)


def test_non_finite_value_is_rejected(detector, valid_readings):
    valid_readings["Torque [Nm]"] = float("nan")

    with pytest.raises(ValueError, match="must be finite"):
        detector.predict(valid_readings)


def test_extra_features_are_rejected(detector, valid_readings):
    valid_readings["Machine failure"] = 0

    with pytest.raises(ValueError, match="Unexpected features"):
        detector.predict(valid_readings)


def test_invalid_type_is_rejected(detector, valid_readings):
    valid_readings["Type"] = 123

    with pytest.raises(TypeError, match="Type must be a string"):
        detector.predict(valid_readings)