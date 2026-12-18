
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.dummy import DummyClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix
)


# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------

df = pd.read_csv("data/processed/orders_model.csv")

y = df["refund_requested"]


# --------------------------------------------------
# 2. SELECT FEATURES
# --------------------------------------------------

feature_columns = [
    "order_hour",
    "items_count",
    "order_value_inr",
    "delivery_distance_km",
    "promised_eta_min",
    "actual_delivery_min",
    "restaurant_rating",
    "customer_age",
    "customer_tenure_days",
    "orders_last_90d",
    "avg_order_value_inr",
    "is_high_value_order",
    "order_month",
    "order_dayofweek",
    "is_weekend",
    "delay_min",
    "delay_ratio",
    "value_per_item",
    "membership_level_code",
    "city_tier_Metro",
    "city_tier_Tier-2",
    "cuisine_category_Biryani",
    "cuisine_category_Chinese",
    "cuisine_category_Desserts",
    "cuisine_category_Fast Food",
    "cuisine_category_North Indian",
    "cuisine_category_South Indian",
    "payment_mode_Card",
    "payment_mode_Cash on Delivery",
    "payment_mode_UPI",
    "payment_mode_Wallet",
    "weather_Clear",
    "weather_Rain"
]

X = df[feature_columns + ["segment"]].copy()

X = pd.get_dummies(
    X,
    columns=["segment"],
    dtype=int
)


# --------------------------------------------------
# 3. TRAIN/TEST SPLIT
# --------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("TRAINING SHAPE:", X_train.shape)
print("TESTING SHAPE:", X_test.shape)


# --------------------------------------------------
# 4. DEFINE MODELS
# --------------------------------------------------

# Baseline
baseline = DummyClassifier(strategy="most_frequent")


# Logistic Regression
logistic_model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        max_iter=1000,
        random_state=42
    ))
])


# Random Forest
rf_model = RandomForestClassifier(
    n_estimators=300,
    random_state=42,
    oob_score=True,
    n_jobs=-1
)


# XGBoost
xgb_model = XGBClassifier(
    n_estimators=200,
    max_depth=3,
    learning_rate=0.1,
    random_state=42,
    eval_metric="logloss",
    n_jobs=1
)


models = {
    "Logistic Regression": logistic_model,
    "Random Forest": rf_model,
    "XGBoost": xgb_model
}


# --------------------------------------------------
# 5. TRAIN AND EVALUATE MODELS
# --------------------------------------------------

results = {}

for name, model in models.items():

    print(f"\nTRAINING {name}...")

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    probabilities = model.predict_proba(X_test)[:, 1]

    results[name] = {
        "Accuracy": accuracy_score(y_test, predictions),
        "Precision": precision_score(
            y_test, predictions, zero_division=0
        ),
        "Recall": recall_score(
            y_test, predictions, zero_division=0
        ),
        "F1-score": f1_score(
            y_test, predictions, zero_division=0
        ),
        "ROC AUC": roc_auc_score(y_test, probabilities)
    }


# --------------------------------------------------
# 6. TEST SET COMPARISON
# --------------------------------------------------

results_df = pd.DataFrame(results).T

print("\nTEST SET MODEL COMPARISON:")
print(results_df.round(4))


# --------------------------------------------------
# 7. RANDOM FOREST OOB SCORE
# --------------------------------------------------

print("\nRANDOM FOREST OOB SCORE:")
print(round(rf_model.oob_score_, 4))


# --------------------------------------------------
# 8. LOGISTIC REGRESSION CONFUSION MATRIX
# --------------------------------------------------

lr_predictions = logistic_model.predict(X_test)

cm = confusion_matrix(
    y_test,
    lr_predictions,
    labels=[0, 1]
)

cm_df = pd.DataFrame(
    cm,
    index=["Actual No Refund", "Actual Refund"],
    columns=["Predicted No Refund", "Predicted Refund"]
)

print("\nLOGISTIC REGRESSION CONFUSION MATRIX:")
print(cm_df)


# --------------------------------------------------
# 9. FIVE-FOLD STRATIFIED CROSS-VALIDATION
# --------------------------------------------------

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

cv_results = []

for name, model in models.items():

    scores = cross_val_score(
        model,
        X_train,
        y_train,
        cv=cv,
        scoring="roc_auc",
        n_jobs=-1
    )

    # Fit model on full training dataset for training ROC AUC
    model.fit(X_train, y_train)

    train_probabilities = model.predict_proba(X_train)[:, 1]

    train_auc = roc_auc_score(
        y_train,
        train_probabilities
    )

    cv_mean = scores.mean()
    cv_std = scores.std()

    overfit_gap = train_auc - cv_mean

    cv_results.append({
        "Model": name,
        "Training ROC AUC": train_auc,
        "CV Mean ROC AUC": cv_mean,
        "CV Std ROC AUC": cv_std,
        "Overfit Gap": overfit_gap
    })

cv_results_df = pd.DataFrame(cv_results)

print("\nFIVE-FOLD STRATIFIED CROSS-VALIDATION RESULTS:")
print(cv_results_df.round(4).to_string(index=False))

print("\nENSEMBLE MODELING COMPLETED SUCCESSFULLY!")

# --------------------------------------------------
# 10. RANDOM FOREST HYPERPARAMETER TUNING
# --------------------------------------------------
from sklearn.model_selection import GridSearchCV

print("\nSTARTING RANDOM FOREST GRID SEARCH...")

# Define Random Forest parameter grid
rf_param_grid = {
    "n_estimators": [100, 200, 300],
    "max_depth": [None, 10, 20],
    "min_samples_split": [2, 5, 10]
}

# Create a new Random Forest estimator
rf_tuning_model = RandomForestClassifier(
    random_state=42,
    class_weight="balanced",
    n_jobs=1
)

# Configure GridSearchCV
rf_grid_search = GridSearchCV(
    estimator=rf_tuning_model,
    param_grid=rf_param_grid,
    scoring="roc_auc",
    cv=cv,
    n_jobs=-1,
    verbose=1
)

# Fit using training data only
rf_grid_search.fit(X_train, y_train)

# Display tuning results
print("\nRANDOM FOREST GRID SEARCH RESULTS")
print( "Total parameter combinations:", len(rf_grid_search.cv_results_["params"]))

print("\nBest parameters:")
print(rf_grid_search.best_params_)

print("\nBest cross-validation ROC AUC:")
print(round(rf_grid_search.best_score_, 4))


# Evaluate tuned model on test dataset
best_rf_model = rf_grid_search.best_estimator_

rf_tuned_predictions = best_rf_model.predict(X_test)

rf_tuned_probabilities = (
    best_rf_model.predict_proba(X_test)[:, 1]
)

print("\nTUNED RANDOM FOREST TEST RESULTS")

print("Accuracy:", round(accuracy_score(y_test, rf_tuned_predictions), 4))

print("Precision:", round(precision_score(y_test, rf_tuned_predictions, zero_division=0), 4))

print("Recall:", round(recall_score(y_test, rf_tuned_predictions, zero_division=0), 4))

print("F1-score:", round(f1_score(y_test, rf_tuned_predictions, zero_division=0), 4))

print("ROC AUC:",round(roc_auc_score(y_test, rf_tuned_probabilities), 4))

print("\nRANDOM FOREST GRID SEARCH COMPLETED!")


# --------------------------------------------------
# 11. XGBOOST HYPERPARAMETER TUNING
# --------------------------------------------------
from sklearn.model_selection import RandomizedSearchCV

print("\nSTARTING XGBOOST RANDOMIZED SEARCH...")

xgb_param_grid = {
    "n_estimators": [100, 200, 300, 400],
    "max_depth": [2, 3, 4, 5],
    "learning_rate": [0.01, 0.05, 0.1, 0.2],
    "subsample": [0.7, 0.8, 1.0],
    "colsample_bytree": [0.7, 0.8, 1.0],
    "min_child_weight": [1, 3, 5],
    "reg_lambda": [1, 5, 10],
    "scale_pos_weight": [1, 5, 8]
}

xgb_tuning_model = XGBClassifier(
    random_state=42,
    eval_metric="logloss",
    n_jobs=1
)

xgb_random_search = RandomizedSearchCV(
    estimator=xgb_tuning_model,
    param_distributions=xgb_param_grid,
    n_iter=20,
    scoring="roc_auc",
    cv=cv,
    random_state=42,
    n_jobs=-1,
    verbose=1
)

xgb_random_search.fit(X_train, y_train)

print("\nXGBOOST RANDOMIZED SEARCH RESULTS")
print("Number of combinations tested:", 20)

print("\nBest parameters:")
print(xgb_random_search.best_params_)

print("\nBest cross-validation ROC AUC:")
print(round(xgb_random_search.best_score_, 4))

best_xgb_model = xgb_random_search.best_estimator_

xgb_tuned_predictions = best_xgb_model.predict(X_test)
xgb_tuned_probabilities = best_xgb_model.predict_proba(X_test)[:, 1]

print("\nTUNED XGBOOST TEST RESULTS")
print("Accuracy:", round(accuracy_score(y_test, xgb_tuned_predictions), 4))
print("Precision:", round(precision_score(y_test, xgb_tuned_predictions, zero_division=0), 4))
print("Recall:", round(recall_score(y_test, xgb_tuned_predictions, zero_division=0), 4))
print("F1-score:", round(f1_score(y_test, xgb_tuned_predictions, zero_division=0), 4))
print("ROC AUC:", round(roc_auc_score(y_test, xgb_tuned_probabilities), 4))

print("\nXGBOOST RANDOMIZED SEARCH COMPLETED!")


# --------------------------------------------------
# 12. THRESHOLD AND BUSINESS COST ANALYSIS
# --------------------------------------------------

print("\nSTARTING THRESHOLD AND COST ANALYSIS...")

# Use tuned XGBoost as the champion candidate
champion_model = best_xgb_model

champion_probabilities = champion_model.predict_proba(X_test)[:, 1]

thresholds = [0.2, 0.3, 0.4, 0.5]

FP_COST = 15
FN_COST = 120

threshold_results = []

for threshold in thresholds:

    predictions = (champion_probabilities >= threshold).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1]
    ).ravel()

    precision = precision_score(
        y_test, predictions, zero_division=0
    )

    recall = recall_score(
        y_test, predictions, zero_division=0
    )

    f1 = f1_score(
        y_test, predictions, zero_division=0
    )

    total_cost = (fp * FP_COST) + (fn * FN_COST)

    threshold_results.append({
        "Threshold": threshold,
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "TP": tp,
        "Precision": round(precision, 4),
        "Recall": round(recall, 4),
        "F1-score": round(f1, 4),
        "Total Cost (INR)": total_cost
    })

threshold_df = pd.DataFrame(threshold_results)

print("\nTHRESHOLD PERFORMANCE AND BUSINESS COST:")
print(threshold_df.to_string(index=False))

# Select threshold with minimum total business cost
best_threshold_row = threshold_df.loc[
    threshold_df["Total Cost (INR)"].idxmin()
]

RISK_THRESHOLD = float(best_threshold_row["Threshold"])

print("\nSELECTED RISK THRESHOLD:", RISK_THRESHOLD)
print("MINIMUM TOTAL BUSINESS COST: INR",
      best_threshold_row["Total Cost (INR)"])

print("\nTHRESHOLD AND COST ANALYSIS COMPLETED!")



# --------------------------------------------------
# 12. LOGISTIC REGRESSION REGULARIZATION: L1 vs L2
# --------------------------------------------------

print("\nSTARTING L1 AND L2 REGULARIZATION ANALYSIS...")

# L2 Regularization
lr_l2 = Pipeline([
    ("scaler", StandardScaler()),
    ("model", LogisticRegression(
        penalty="l2",
        solver="liblinear",
        C=1.0,
        max_iter=2000,
        random_state=42
    ))
])

# L1 Regularization
lr_l1 = Pipeline([
    ("scaler", StandardScaler()),
    ("model", LogisticRegression(
        penalty="l1",
        solver="liblinear",
        C=1.0,
        max_iter=2000,
        random_state=42
    ))
])

lr_l2.fit(X_train, y_train)
lr_l1.fit(X_train, y_train)

l2_coefficients = lr_l2.named_steps["model"].coef_[0]
l1_coefficients = lr_l1.named_steps["model"].coef_[0]

l2_zero_count = (l2_coefficients == 0).sum()
l1_zero_count = (l1_coefficients == 0).sum()

# Use X_train.columns because it includes all 36 model features
l1_removed_features = [
    X_train.columns[i]
    for i, coefficient in enumerate(l1_coefficients)
    if coefficient == 0
]

print("\nREGULARIZATION COMPARISON")
print("L2 exact-zero coefficients:", l2_zero_count)
print("L1 exact-zero coefficients:", l1_zero_count)

print("\nFEATURES REMOVED BY L1:")
print(l1_removed_features)

print("\nL1 AND L2 REGULARIZATION COMPLETED!")



# --------------------------------------------------
# 13. RANDOM FOREST FEATURE IMPORTANCE
# --------------------------------------------------

print("\nSTARTING RANDOM FOREST FEATURE IMPORTANCE...")

rf_interpretation = RandomForestClassifier(
    n_estimators=300,
    random_state=42,
    oob_score=True,
    n_jobs=-1
)

rf_interpretation.fit(X_train, y_train)

print("\nRANDOM FOREST OOB SCORE:")
print(round(rf_interpretation.oob_score_, 4))

importance_df = pd.DataFrame({
    "Feature": X_train.columns,
    "Importance": rf_interpretation.feature_importances_
})

importance_df = importance_df.sort_values(
    by="Importance",
    ascending=False
)

top_10_features = importance_df.head(10)

print("\nTOP 10 RANDOM FOREST FEATURES:")
print(top_10_features.to_string(index=False))

print("\nRANDOM FOREST FEATURE IMPORTANCE COMPLETED!")



# --------------------------------------------------
# 14. PERMUTATION IMPORTANCE
# --------------------------------------------------

from sklearn.inspection import permutation_importance

print("\nSTARTING PERMUTATION IMPORTANCE...")

permutation_result = permutation_importance(
    rf_interpretation,
    X_test,
    y_test,
    scoring="roc_auc",
    n_repeats=10,
    random_state=42,
    n_jobs=-1
)

permutation_df = pd.DataFrame({
    "Feature": X_test.columns,
    "Permutation Importance": permutation_result.importances_mean
})

# Keep the same 10 features identified by Random Forest importance
permutation_top10 = permutation_df[
    permutation_df["Feature"].isin(top_10_features["Feature"])
].sort_values(
    by="Permutation Importance",
    ascending=False
)

print("\nPERMUTATION IMPORTANCE FOR TOP 10 FEATURES:")
print(permutation_top10.to_string(index=False))

print("\nPOSSIBLE LOW-SIGNAL FEATURES:")
print(
    permutation_top10[
        permutation_top10["Permutation Importance"] <= 0
    ].to_string(index=False)
)

print("\nPERMUTATION IMPORTANCE COMPLETED!")



# --------------------------------------------------
# 15. FAIRNESS ANALYSIS: METRO vs TIER-2
# --------------------------------------------------

print("\nSTARTING FAIRNESS ANALYSIS...")

from sklearn.metrics import confusion_matrix

# Use the tuned XGBoost champion
champion_model = best_xgb_model

# Generate test probabilities
champion_probabilities = champion_model.predict_proba(X_test)[:, 1]

# Apply the selected risk threshold
RISK_THRESHOLD = 0.4

fairness_predictions = (
    champion_probabilities >= RISK_THRESHOLD
).astype(int)

# Recover original test rows using their preserved indices
test_groups = np.where(
    X_test["city_tier_Metro"] == 1,
    "Metro",
    "Tier-2"
)

fairness_df = pd.DataFrame({
    "Actual": y_test,
    "Predicted": fairness_predictions,
    "City_Tier": test_groups
})

print("\nGROUP-WISE FAIRNESS METRICS:")

fairness_results = []

for group in ["Metro", "Tier-2"]:

    group_df = fairness_df[
        fairness_df["City_Tier"] == group
    ]

    tn, fp, fn, tp = confusion_matrix(
        group_df["Actual"],
        group_df["Predicted"],
        labels=[0, 1]
    ).ravel()

    group_size = len(group_df)

    actual_positive = tp + fn
    predicted_positive = tp + fp

    risky_prediction_share = (
        predicted_positive / group_size
        if group_size > 0 else 0
    )

    recall = (
        tp / actual_positive
        if actual_positive > 0 else 0
    )

    precision = (
        tp / predicted_positive
        if predicted_positive > 0 else 0
    )

    fairness_results.append({
        "Group": group,
        "Group Size": group_size,
        "Actual Refunds": actual_positive,
        "Predicted Refunds": predicted_positive,
        "Risky Prediction Share": risky_prediction_share,
        "Recall": recall,
        "Precision": precision,
        "TP": tp,
        "FP": fp,
        "FN": fn,
        "TN": tn
    })

fairness_table = pd.DataFrame(fairness_results)

print(
    fairness_table.to_string(
        index=False,
        formatters={
            "Risky Prediction Share": "{:.4f}".format,
            "Recall": "{:.4f}".format,
            "Precision": "{:.4f}".format
        }
    )
)

# Calculate absolute differences between groups
metro = fairness_table[
    fairness_table["Group"] == "Metro"
].iloc[0]

tier2 = fairness_table[
    fairness_table["Group"] == "Tier-2"
].iloc[0]

print("\nABSOLUTE FAIRNESS GAPS:")

print(
    "Risky prediction share gap:",
    round(abs(
        metro["Risky Prediction Share"] -
        tier2["Risky Prediction Share"]
    ), 4)
)

print(
    "Recall gap:",
    round(abs(metro["Recall"] - tier2["Recall"]), 4)
)

print(
    "Precision gap:",
    round(abs(metro["Precision"] - tier2["Precision"]), 4)
)

print("\nFAIRNESS ANALYSIS COMPLETED!")



# --------------------------------------------------
# 16. MODEL VERSIONING
# --------------------------------------------------

import os
import joblib

print("\nSTARTING MODEL VERSIONING...")

# Create models directory if it does not exist
os.makedirs("models", exist_ok=True)

# ------------------------------------------
# MODEL V1: BEST UNTUNED BASELINE
# ------------------------------------------

baseline_model = Pipeline([
    ("scaler", StandardScaler()),
    ("model", LogisticRegression(
        penalty="l2",
        solver="liblinear",
        max_iter=2000,
        random_state=42
    ))
])

baseline_model.fit(X_train, y_train)

joblib.dump(
    baseline_model,
    "models/model_v1.pkl"
)

print("\nMODEL V1 SAVED: models/model_v1.pkl")

# ------------------------------------------
# MODEL V2: TUNED XGBOOST CHAMPION
# ------------------------------------------

joblib.dump(
    best_xgb_model,
    "models/model_v2.pkl"
)

print("MODEL V2 SAVED: models/model_v2.pkl")

# ------------------------------------------
# VERIFY MODEL LOADING
# ------------------------------------------

loaded_v1 = joblib.load("models/model_v1.pkl")
loaded_v2 = joblib.load("models/model_v2.pkl")

print("\nMODEL LOADING VERIFICATION:")

print("Model V1 loaded:", loaded_v1 is not None)
print("Model V2 loaded:", loaded_v2 is not None)

# Verify predictions can be generated
v1_test_predictions = loaded_v1.predict(X_test)
v2_test_predictions = loaded_v2.predict(X_test)

print("\nMODEL PREDICTION VERIFICATION:")
print("Model V1 predictions generated:", len(v1_test_predictions))
print("Model V2 predictions generated:", len(v2_test_predictions))

print("\nMODEL VERSIONING COMPLETED SUCCESSFULLY!")

