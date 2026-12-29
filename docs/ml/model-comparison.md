# Model Comparison: Logistic Regression vs XGBoost

## 1. Overview

This document compares the initial Logistic Regression and XGBoost models developed for the MechSense-AI predictive maintenance module.

**Task:** Binary classification
**Target:** Machine failure
**Dataset:** AI4I 2020 Predictive Maintenance Dataset
**Evaluation:** 80:20 stratified train-test split
**Random State:** 42
**Classification Threshold:** 0.5 for both models

These results represent an initial benchmark, not verified real-world industrial performance.

## 2. Dataset

Both models use the same AI4I 2020 dataset.

| Property | Value |
|---|---:|
| Total records | 10,000 |
| Training records | 8,000 |
| Testing records | 2,000 |
| Training failure records | 271 |
| Testing failure records | 68 |
| Training normal records | 7,729 |
| Testing normal records | 1,932 |
| Failure proportion | 3.39% |

The dataset is synthetic. Results must not be interpreted as proof of real-world machine performance.

Dataset source: https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset

DOI: https://doi.org/10.24432/C5HS5C

## 3. Features and Preprocessing

Both models use:

- Type
- Air temperature [K]
- Process temperature [K]
- Rotational speed [rpm]
- Torque [Nm]
- Tool wear [min]

Target column: `Machine failure`.

Failure subtype columns are excluded to prevent target leakage.

### Logistic Regression

- OneHotEncoder for categorical machine type.
- StandardScaler for numerical features.
- Scikit-learn Pipeline combines preprocessing and classification.

### XGBoost

- OneHotEncoder for categorical machine type.
- Numerical features passed through without scaling.
- Scikit-learn Pipeline combines preprocessing and classification.
- `scale_pos_weight` handles class imbalance.

XGBoost training class weight:

`7729 / 271 = 28.5203`


## 4. Model Configuration

### Logistic Regression

- Model: LogisticRegression
- Numerical preprocessing: StandardScaler
- Categorical preprocessing: OneHotEncoder
- Class balancing: class_weight="balanced"
- Evaluation threshold: 0.5

### XGBoost

- Model: XGBClassifier
- n_estimators: 300
- max_depth: 4
- learning_rate: 0.05
- subsample: 0.8
- colsample_bytree: 0.8
- scale_pos_weight: 28.5203
- eval_metric: logloss
- random_state: 42

## 5. Evaluation Metrics

Because machine failures are relatively rare, accuracy alone is not sufficient.

The comparison uses:

- Precision: Proportion of predicted failures that were actual failures.
- Recall: Proportion of actual failures detected by the model.
- F1-score: Harmonic mean of precision and recall.
- PR-AUC: Area under the Precision-Recall curve.
- False Positives: Normal records incorrectly classified as failures.
- False Negatives: Actual failures incorrectly classified as normal.

## 6. Model Performance Comparison

Both models were evaluated on the same test split using the default classification threshold of 0.5.

| Metric | Logistic Regression | XGBoost |
|---|---:|---:|
| Precision | 0.1418 | 0.5234 |
| Recall | 0.8235 | 0.8235 |
| F1-score | 0.2419 | 0.6400 |
| PR-AUC | 0.3818 | 0.7988 |
| False Positives | 339 | 51 |
| False Negatives | 12 | 12 |
| False Alarm Rate | 0.1755 | 0.0264 |
| Missed Failure Rate | 0.1765 | 0.1765 |

## 7. Confusion Matrix Comparison

### Logistic Regression

TN, FP / FN, TP

[[1593, 339],
 [12, 56]]

### XGBoost

TN, FP / FN, TP

[[1881, 51],
 [12, 56]]

Both models detected 56 out of 68 failure records. XGBoost produced substantially fewer false alarms while maintaining the same recall on this test split.

## 8. Analysis

The initial results show that XGBoost performs better than Logistic Regression across the reported comparison metrics.

1. Recall remains 82.35% for both models.
2. XGBoost reduces false positives from 339 to 51.
3. Precision improves from 14.18% to 52.34%.
4. F1-score improves from 0.2419 to 0.6400.
5. PR-AUC improves from 0.3818 to 0.7988.
6. Both models produce 12 false negatives.

These findings are limited to the current dataset and evaluation split.

## 9. Limitations

1. The AI4I 2020 dataset is synthetic and does not represent complete real-world industrial operating conditions.
2. Evaluation is based on a single stratified train-test split.
3. The default classification threshold of 0.5 was used for both models.
4. Hyperparameter tuning and validation-based threshold selection have not yet been performed.
5. Results require validation using real industrial sensor data before practical deployment.
6. XGBoost is an initial benchmark candidate, not a confirmed production model.

## 10. Conclusion

XGBoost achieved better precision, F1-score and PR-AUC than Logistic Regression while maintaining the same recall on the current test split. It also reduced false positives significantly. Therefore, XGBoost will be considered the initial candidate for further experimentation. Additional validation, tuning and real-world industrial data evaluation are required before production deployment.

## 11. Future Work

1. Perform hyperparameter tuning using a separate validation set.
2. Select the classification threshold based on industrial requirements and validation data.
3. Perform feature importance analysis and SHAP-based model explainability.
4. Evaluate model performance using additional datasets.
5. Develop a reusable inference pipeline for model predictions.
6. Integrate the selected model with the MechSense-AI backend API.
7. Validate the system using real industrial sensor data.

## 12. Validation-Based Threshold Selection

The XGBoost training pipeline was updated to use a stratified 60/20/20 split for training, validation, and final testing.

- Training records: 6,000
- Validation records: 2,000
- Testing records: 2,000
- Threshold search range: 0.10 to 0.90, in increments of 0.05
- Selected threshold: 0.85
- Validation F1-score: 0.6949

### Final Test Results

- Precision: 0.8182
- Recall: 0.6618
- F1-score: 0.7317
- PR-AUC: 0.7883
- True negatives: 1922
- False positives: 10
- False negatives: 23
- True positives: 45

### Analysis

The selected threshold reduces false positives, but the final test results show that 23 of 68 failure records were missed. This represents a missed failure rate of 33.82%. The threshold therefore involves a significant trade-off between false alarms and missed failures. A threshold of 0.85 is an experimental result, not a production recommendation. Future threshold selection should consider industrial risk and recall requirements, using validation data only.

The AI4I 2020 dataset is synthetic. These results do not establish real-world industrial performance.
