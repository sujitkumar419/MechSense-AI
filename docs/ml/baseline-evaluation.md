# Logistic Regression Baseline Evaluation

## 1. Overview

This document presents the baseline evaluation of the Logistic Regression model developed for the MechSense-AI predictive maintenance module.

The objective is to establish an initial machine failure classification benchmark before evaluating more advanced models.

**Model:** Logistic Regression  
**Task:** Binary classification  
**Target:** Machine failure  
**Evaluation dataset:** AI4I 2020 Predictive Maintenance Dataset

## 2. Dataset

The model uses the AI4I 2020 Predictive Maintenance Dataset from the UCI Machine Learning Repository.

| Property | Value |
|---|---:|
| Total records | 10,000 |
| Total columns | 14 |
| Normal records | 9,661 |
| Failure records | 339 |
| Failure proportion | 3.39% |
| Missing values | 0 |
| Duplicate rows | 0 |

The dataset is synthetic. These results do not establish real-world industrial performance.

Dataset source: https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset

DOI: https://doi.org/10.24432/C5HS5C

License: Creative Commons Attribution 4.0 International (CC BY 4.0).

## 3. Features and Preprocessing

The model uses the following input features:

- Type
- Air temperature [K]
- Process temperature [K]
- Rotational speed [rpm]
- Torque [Nm]
- Tool wear [min]

Target column:

- Machine failure

Preprocessing:

- OneHotEncoder for categorical machine type.
- StandardScaler for numerical features.
- Unknown categorical values are handled using `handle_unknown="ignore"`.
- Failure subtype columns are excluded to prevent target leakage.

The transformed feature matrix contains 8 features.

## 4. Training Methodology

| Parameter | Configuration |
|---|---|
| Model | Logistic Regression |
| Training records | 8,000 |
| Testing records | 2,000 |
| Test size | 20% |
| Random state | 42 |
| Stratification | Enabled |
| Class weighting | Balanced |
| Maximum iterations | 1,000 |
| Classification threshold | 0.5 |

The preprocessing transformer and classifier are combined into a single Scikit-learn Pipeline.

The pipeline is fitted on training data and evaluated on held-out test data.

## 5. Baseline Performance

The following metrics were obtained at the default classification threshold of 0.5.

| Metric | Result |
|---|---:|
| Precision | 0.1418 |
| Recall | 0.8235 |
| F1-score | 0.2419 |
| PR-AUC | 0.3818 |
| Accuracy | 82.45% |

### Metric interpretation

- Precision: 14.18% of predicted failures were actual failures.
- Recall: 82.35% of actual failures were detected.
- F1-score: 0.2419, indicating a substantial precision-recall trade-off.
- PR-AUC: 0.3818, measuring precision-recall performance across thresholds.

Accuracy alone is not sufficient because the dataset has a highly imbalanced target distribution.

## 6. Confusion Matrix

At threshold 0.5:

| | Predicted Normal | Predicted Failure |
|---|---:|---:|
| Actual Normal | 1,593 (TN) | 339 (FP) |
| Actual Failure | 12 (FN) | 56 (TP) |

### Error analysis

- True Negatives (TN): 1,593
- False Positives (FP): 339
- False Negatives (FN): 12
- True Positives (TP): 56

**False Alarm Rate:** 17.55%

**Missed Failure Rate:** 17.65%

False positives represent normal records incorrectly classified as failures.

False negatives represent actual failure records incorrectly classified as normal.

Both error types require attention in predictive maintenance applications.

## 7. Classification Report

| Class | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| Normal (0) | 0.99 | 0.82 | 0.90 | 1,932 |
| Failure (1) | 0.14 | 0.82 | 0.24 | 68 |

The failure class is the primary class of interest for predictive maintenance.

## 8. Threshold Analysis

Exploratory threshold comparison on the test set:

| Threshold | Precision | Recall | F1-score | FP | FN |
|---|---:|---:|---:|---:|---:|
| 0.3 | 0.0920 | 0.9265 | 0.1673 | 622 | 5 |
| 0.4 | 0.1151 | 0.8971 | 0.2040 | 469 | 7 |
| 0.5 | 0.1418 | 0.8235 | 0.2419 | 339 | 12 |
| 0.6 | 0.1831 | 0.7647 | 0.2955 | 232 | 16 |
| 0.7 | 0.2500 | 0.7353 | 0.3731 | 150 | 18 |

Increasing the threshold improves precision and reduces false alarms in these observed results, but it also reduces recall and increases missed failures.

The 0.7 threshold produced the highest F1-score among the five tested values. It is not selected as a production threshold.

**Evaluation limitation:** These threshold comparisons use the test set and are exploratory. A separate validation set must be used for threshold selection, followed by final evaluation on an untouched test set.

## 9. Saved Model

Model artifact:

`ml/saved_models/logistic_regression_baseline.joblib`

The saved Scikit-learn Pipeline includes both preprocessing and the trained classifier.

The model artifact is excluded from Git using `.gitignore`.

## 10. Limitations

- The dataset is synthetic and does not represent verified real-world machine operation.
- The failure class is highly imbalanced.
- The baseline produces a relatively high number of false alarms.
- Threshold comparisons require independent validation.
- Performance must be evaluated on representative real industrial data before deployment.
- This model is a decision-support component, not an autonomous machine-control system.

## 11. Next Steps

1. Establish a separate validation strategy for threshold selection.
2. Train an XGBoost classifier.
3. Compare Logistic Regression and XGBoost using Precision, Recall, F1-score and PR-AUC.
4. Perform further error analysis.
5. Evaluate model calibration and operational requirements.
6. Validate on representative industrial data when available.

## 12. Conclusion

The Logistic Regression model establishes the first predictive maintenance classification baseline for MechSense-AI.

It achieves 82.35% recall at the default threshold, detecting 56 of the 68 failure records in the test set. However, its 14.18% precision indicates a substantial false-alarm burden.

Further experimentation and validation are required before considering operational use.

---

**Project:** MechSense-AI  
**Module:** Machine Learning  
**Evaluation Stage:** Baseline Model
