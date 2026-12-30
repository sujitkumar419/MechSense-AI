from src.anomaly_detection.inference import AnomalyDetector

anomaly_detector = AnomalyDetector()


def detect_anomaly(sensor_readings: dict) -> dict:
    """Detect anomalous industrial sensor readings."""
    return anomaly_detector.predict(sensor_readings)