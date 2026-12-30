# Anomaly Detection Guide

## Overview

MechSense-AI uses an Isolation Forest model to identify unusual industrial sensor readings.

Unlike failure prediction, anomaly detection is an unsupervised task. It does not use the `Machine failure` target during training.

## Model Details

- Algorithm: Isolation Forest
- Estimators: 200
- Contamination: 0.03
- Random state: 42
- Training dataset: AI4I 2020
- Training records: 10,000

The contamination value is an experimental starting assumption, not a verified real-world anomaly rate.

## Required Sensor Features

The model expects six input features:

| Feature | Example |
|---|---:|
| Type | M |
| Air temperature [K] | 300.0 |
| Process temperature [K] | 310.0 |
| Rotational speed [rpm] | 1500 |
| Torque [Nm] | 40.0 |
| Tool wear [min] | 100 |

## Training

Run this command from the repository root:

```powershell
uv run --project ml python -m ml.training.train_anomaly_detector
```

The training script saves:

- `ml/saved_models/isolation_forest.joblib`
- `ml/saved_models/isolation_forest_metadata.json`

The model binary is ignored by Git; the training script and metadata are tracked.

## Inference

The reusable inference interface is implemented in:

`ml/src/anomaly_detection/inference.py`

The `AnomalyDetector` class loads the trained model and validates incoming sensor readings before prediction.

Example usage:

```python
from src.anomaly_detection.inference import AnomalyDetector

detector = AnomalyDetector()

readings = {
    "Type": "M",
    "Air temperature [K]": 300.0,
    "Process temperature [K]": 310.0,
    "Rotational speed [rpm]": 1500,
    "Torque [Nm]": 40.0,
    "Tool wear [min]": 100,
}

result = detector.predict(readings)
print(result)
```

## Response Fields

- `anomaly_score`: Isolation Forest decision score.
- `is_anomaly`: Boolean indicating whether the reading is flagged as anomalous.
- `status`: Either `normal` or `anomaly`.

