
# --------------------------------------------------
# SWIGGY CARE COPILOT - PREDICTION MODULE
# --------------------------------------------------

import pandas as pd
import joblib
from pathlib import Path
import numpy as np

# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"

# Selected risk threshold from Part B Task 6
RISK_THRESHOLD = 0.4

# Exact feature order used during model training
FEATURE_COLUMNS = [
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
    "weather_Rain",
    "segment_0",
    "segment_1",
    "segment_2"
]


# --------------------------------------------------
# 2. LOAD MODEL
# --------------------------------------------------

def load_model(version="v2"):

    model_path = MODEL_DIR / f"model_{version}.pkl"

    if not model_path.exists():
        raise FileNotFoundError(
            f"Model file not found: {model_path}"
        )

    model = joblib.load(model_path)

    return model


# --------------------------------------------------
# 3. PREPARE INPUT FEATURES
# --------------------------------------------------



def prepare_features(order_dict):
    input_df = pd.DataFrame([order_dict])

    # Convert the customer segment into one-hot columns.
    if "segment" in input_df.columns:
        segment_values = pd.to_numeric(input_df["segment"])

        for i in range(3):
            input_df[f"segment_{i}"] = (
                segment_values == i
            ).astype(int)

    # Identify missing features.
    missing_features = [
        col for col in FEATURE_COLUMNS
        if col not in input_df.columns
    ]

    # Missing categorical dummy columns should be zero.
    dummy_prefixes = (
        "city_tier_",
        "cuisine_category_",
        "payment_mode_",
        "weather_",
        "segment_"
    )

    missing_non_dummy = [
        col for col in missing_features
        if not col.startswith(dummy_prefixes)
    ]

    if missing_non_dummy:
        raise ValueError(
            f"Missing required features: {missing_non_dummy}"
        )

    for col in missing_features:
        input_df[col] = 0

    # Return features in the exact training order.
    return input_df[FEATURE_COLUMNS]


# --------------------------------------------------
# 4. PREDICT ONE ORDER
# --------------------------------------------------

def predict_one(order_dict):

    model = load_model("v2")

    input_df = prepare_features(order_dict)

    input_array = input_df.to_numpy(dtype=np.float32)

    refund_probability = model.predict_proba(
    input_array)[0][1]

    risk_prediction = (
        "High Risk"
        if refund_probability >= RISK_THRESHOLD
        else "Low Risk"
    )

    return {
        "refund_probability": round(
            float(refund_probability), 4
        ),
        "risk_prediction": risk_prediction,
        "risk_threshold": RISK_THRESHOLD
    }


# --------------------------------------------------
# 5. PREDICT BATCH OF ORDERS
# --------------------------------------------------

def predict_batch(input_csv, output_csv):

    input_path = Path(input_csv)

    if not input_path.is_absolute():
        input_path = BASE_DIR / input_path

    output_path = Path(output_csv)

    if not output_path.is_absolute():
        output_path = BASE_DIR / output_path

    # Load champion model
    model = load_model("v2")

    # Read input CSV FIRST
    input_df = pd.read_csv(input_path)

    # Convert segment into the three training columns
    if "segment" in input_df.columns:

        segment_values = pd.to_numeric(
            input_df["segment"]
        )

        for i in range(3):
            input_df[f"segment_{i}"] = (
                segment_values == i
            ).astype(int)

    # Check required features
    missing_features = [
        col for col in FEATURE_COLUMNS
        if col not in input_df.columns
    ]

    if missing_features:
        raise ValueError(
            f"Input CSV is missing required features: "
            f"{missing_features}"
        )

    # Arrange features in exact training order
    X = input_df[FEATURE_COLUMNS]

    # Generate refund probabilities
    probabilities = model.predict_proba(X)[:, 1]

    # Add predictions
    input_df["refund_probability"] = probabilities.round(4)

    input_df["risk_prediction"] = [
        "High Risk" if p >= RISK_THRESHOLD else "Low Risk"
        for p in probabilities
    ]

    input_df["risk_threshold"] = RISK_THRESHOLD

    # Create output directory
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Save results
    input_df.to_csv(output_path, index=False)

    print("\nBATCH PREDICTION COMPLETED!")
    print("Total orders processed:", len(input_df))
    print(
        "High-risk orders:",
        (input_df["risk_prediction"] == "High Risk").sum()
    )
    print(
        "Low-risk orders:",
        (input_df["risk_prediction"] == "Low Risk").sum()
    )
    print("Output saved to:", output_path)

    return input_df


print("Swiggy Care Copilot prediction module loaded successfully.")
