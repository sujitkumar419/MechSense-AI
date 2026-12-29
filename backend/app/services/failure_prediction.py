from src.failure_prediction.inference import FailurePredictor

failure_predictor = FailurePredictor()


def predict_failure(sensor_readings: dict) -> dict:
    """Generate a failure prediction from sensor readings."""
    return failure_predictor.predict(sensor_readings)