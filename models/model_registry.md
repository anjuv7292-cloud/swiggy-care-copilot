# Model Registry

Project: Swiggy Care Copilot  
Training dataset: `data/processed/orders_model.csv`  
Training samples: 3,200  
Testing samples: 800  
Training date: 2026-12-17

## Model V1 – Baseline

- **File:** `models/model_v1.pkl`
- **Model type:** Logistic Regression
- **Preprocessing:** StandardScaler
- **Regularization:** L2
- **Solver:** liblinear
- **Maximum iterations:** 2,000
- **Random state:** 42
- **5-fold CV ROC AUC:** 0.7637
- **Test ROC AUC:** 0.7905 (V1 uses the liblinear solver; the default-solver baseline in the Part B comparison table gives 0.7901)
- **Test F1-score:** 0.3429
- **Purpose:** Baseline model for comparison.

## Model V2 – Champion

- **File:** `models/model_v2.pkl`
- **Model type:** Tuned XGBoost Classifier
- **n_estimators:** 400
- **max_depth:** 2
- **learning_rate:** 0.01
- **subsample:** 1.0
- **colsample_bytree:** 0.8
- **min_child_weight:** 3
- **reg_lambda:** 5
- **scale_pos_weight:** 8
- **random_state:** 42
- **5-fold CV ROC AUC:** 0.7725
- **Test ROC AUC:** 0.7923
- **Test F1-score:** 0.3510
- **Selected risk threshold:** 0.4
- **Purpose:** Champion model for refund-risk prediction.

## Model Selection

Model V2 was selected as the champion because it achieved the highest five-fold cross-validation ROC AUC among the tuned models (0.7725). The selected operational risk threshold is 0.4 based on the minimum estimated business cost of ₹6,240 on the test dataset.
