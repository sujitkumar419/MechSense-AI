import sys
from pathlib import Path

from fastapi.testclient import TestClient

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.main import app

client = TestClient(app)

VALID_PAYLOAD = {
    "Type": "M",
    "Air temperature [K]": 300.0,
    "Process temperature [K]": 310.0,
    "Rotational speed [rpm]": 1500,
    "Torque [Nm]": 40.0,
    "Tool wear [min]": 100,
}


def test_valid_failure_prediction():
    response = client.post(
        "/api/v1/predictions/failure",
        json=VALID_PAYLOAD,
    )

    assert response.status_code == 200

    result = response.json()
    assert 0 <= result["failure_probability"] <= 1
    assert result["prediction"] in [0, 1]
    assert 0 <= result["threshold"] <= 1
    assert result["status"] in ["normal", "warning"]


def test_missing_feature_returns_422():
    payload = VALID_PAYLOAD.copy()
    payload.pop("Torque [Nm]")

    response = client.post(
        "/api/v1/predictions/failure",
        json=payload,
    )

    assert response.status_code == 422


def test_extra_feature_returns_422():
    payload = VALID_PAYLOAD.copy()
    payload["unexpected_feature"] = 123

    response = client.post(
        "/api/v1/predictions/failure",
        json=payload,
    )

    assert response.status_code == 422