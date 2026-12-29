# ML Inference Guide

## Overview

Reusable FailurePredictor interface for XGBoost-based machine failure-risk prediction.

## Required sensor features

| Feature | Example |
|---|---:|
| Type | M |
| Air temperature [K] | 298.1 |
| Process temperature [K] | 308.6 |
| Rotational speed [rpm] | 1500 |
| Torque [Nm] | 40.0 |
| Tool wear [min] | 100 |

All six features are required. Numerical values must be finite.

## Usage

Run from the ML project environment:

```python
from src.failure_prediction.inference import FailurePredictor

predictor = FailurePredictor()

sensor_readings = {
    "Type": "M",
    "Air temperature [K]": 298.1,
    "Process temperature [K]": 308.6,
    "Rotational speed [rpm]": 1500,
    "Torque [Nm]": 40.0,
    "Tool wear [min]": 100,
}

result = predictor.predict(sensor_readings)
print(result)
```

## Response fields

- `failure_probability`: Estimated failure probability between 0 and 1.
- `prediction`: Binary output based on the configured threshold.
- `threshold`: Threshold loaded from model metadata.
- `status`: `warning` or `normal` based on the prediction.

## Input validation

Rejects non-dictionary inputs, missing or unexpected features, invalid machine type, non-numeric values, booleans, NaN and infinity.

## Model files

- Model: `ml/saved_models/xgboost_baseline.joblib`
- Metadata: `ml/saved_models/xgboost_metadata.json`

## Limitations

This is an experimental decision-support component trained on the AI4I 2020 benchmark dataset. Predictions are not confirmed machine diagnoses or proof of real-world machine health. The selected threshold is experimental, not production-ready. Real deployment requires representative industrial data, risk analysis, monitoring and engineer approval. No automatic machine-control or shutdown commands are issued.
