
# --------------------------------------------------
# SWIGGY CARE COPILOT - PREDICTION MODULE
# --------------------------------------------------

from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from src.features import build_features


BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"

SEGMENTS_PATH = BASE_DIR / "data" / "processed" / "customer_segments.csv"

RISK_THRESHOLD = 0.4
MODEL_VERSION = "v2"


# Exact feature order used during model training.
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


def load_model(version=MODEL_VERSION):
    """Load the selected refund-risk model."""
    model_path = MODEL_DIR / f"model_{version}.pkl"

    if not model_path.exists():
        raise FileNotFoundError(
            f"Model file not found: {model_path}"
        )

    return joblib.load(model_path)


def _add_customer_segments(df):
    """Attach customer segments using customer_id."""
    df = df.copy()

    if "segment" in df.columns:
        return df

    segment_columns = [
        "segment_0",
        "segment_1",
        "segment_2"
    ]

    if all(col in df.columns for col in segment_columns):
        return df

    if "customer_id" not in df.columns:
        raise ValueError(
            "Customer ID or customer segment is required."
        )

    segments = pd.read_csv(SEGMENTS_PATH)

    df = df.merge(
        segments,
        on="customer_id",
        how="left",
        validate="many_to_one"
    )

    if df["segment"].isna().any():
        raise ValueError(
            "Customer segment not found for one or more customers."
        )

    return df


def prepare_features(order_dict):
    """
    Convert one cleaned order record into model features.

    Supports both raw cleaned order records and already
    engineered feature dictionaries.
    """
    input_df = pd.DataFrame([order_dict])

    if not all(
        column in input_df.columns
        for column in FEATURE_COLUMNS
    ):
        input_df = _add_customer_segments(input_df)

        if "order_date" in input_df.columns:
            input_df["order_date"] = pd.to_datetime(
                input_df["order_date"],
                errors="raise"
            )

            input_df = build_features(input_df)

    if "segment" in input_df.columns:
        segment_values = pd.to_numeric(
            input_df["segment"],
            errors="raise"
        )

        for i in range(3):
            input_df[f"segment_{i}"] = (
                segment_values == i
            ).astype(int)

    missing_features = [
        col for col in FEATURE_COLUMNS
        if col not in input_df.columns
    ]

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

    return input_df[FEATURE_COLUMNS].astype(np.float32)


def predict_one(order_dict):
    """
    Predict refund probability for one order.

    Returns the full-precision probability and risk classification.
    """
    model = load_model()

    input_df = prepare_features(order_dict)

    probability = float(
        model.predict_proba(input_df)[0][1]
    )

    return {
        "refund_probability": probability,
        "risk_prediction": (
            "High Risk"
            if probability >= RISK_THRESHOLD
            else "Low Risk"
        ),
        "risk_threshold": RISK_THRESHOLD
    }


def predict_batch(input_csv, output_csv):
    """
    Predict refund risk for every order in a CSV file.

    Uses the same feature preparation as predict_one().
    Returns full-precision probabilities in a DataFrame.
    The saved CSV rounds probabilities to six decimal places.
    """
    input_path = Path(input_csv)

    if not input_path.is_absolute():
        input_path = BASE_DIR / input_path

    output_path = Path(output_csv)

    if not output_path.is_absolute():
        output_path = BASE_DIR / output_path

    input_df = pd.read_csv(input_path)

    # Apply the same transformations used for single predictions.
    feature_source = _add_customer_segments(input_df)

    feature_source["order_date"] = pd.to_datetime(
        feature_source["order_date"],
        errors="raise"
    )

    engineered_df = build_features(feature_source)

    # Convert segment into the training one-hot representation.
    segment_values = pd.to_numeric(
        engineered_df["segment"],
        errors="raise"
    )

    for i in range(3):
        engineered_df[f"segment_{i}"] = (
            segment_values == i
        ).astype(int)

    missing = [
        col for col in FEATURE_COLUMNS
        if col not in engineered_df.columns
    ]

    for col in missing:
        if col.startswith((
            "city_tier_",
            "cuisine_category_",
            "payment_mode_",
            "weather_",
            "segment_"
        )):
            engineered_df[col] = 0
        else:
            raise ValueError(
                f"Missing required feature: {col}"
            )

    X = engineered_df[FEATURE_COLUMNS].astype(np.float32)

    model = load_model()

    probabilities = model.predict_proba(X)[:, 1]

    # Keep full precision in the returned DataFrame.
    output_df = input_df.copy()

    output_df["refund_probability"] = probabilities

    output_df["risk_prediction"] = np.where(
        probabilities >= RISK_THRESHOLD,
        "High Risk",
        "Low Risk"
    )

    output_df["risk_threshold"] = RISK_THRESHOLD

    # Round only the CSV output.
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    csv_output = output_df.copy()

    csv_output["refund_probability"] = (
        csv_output["refund_probability"].round(6)
    )

    csv_output.to_csv(
        output_path,
        index=False
    )

    print("BATCH PREDICTION COMPLETED")
    print("Orders processed:", len(output_df))
    print(
        "High-risk orders:",
        (output_df["risk_prediction"] == "High Risk").sum()
    )
    print(
        "Low-risk orders:",
        (output_df["risk_prediction"] == "Low Risk").sum()
    )
    print("Output saved to:", output_path)

    return output_df


if __name__ == "__main__":
    print("Swiggy Care Copilot prediction module loaded.")
