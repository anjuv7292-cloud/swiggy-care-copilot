
"""Tools used by the Swiggy Care Copilot agent."""

import re
from pathlib import Path

import pandas as pd
import json
import subprocess
import sys

from src.features import build_features
from src.predict import RISK_THRESHOLD, FEATURE_COLUMNS
from src.rag import retrieve


BASE_DIR = Path(__file__).resolve().parent.parent
ORDERS_PATH = BASE_DIR / "data" / "processed" / "orders_clean.csv"


def get_order_details(order_id):
    """Return delivery, payment, value and membership details for an order."""

    if not isinstance(order_id, str) or not re.fullmatch(r"ORD\d{6}", order_id):
        return {"error": "Invalid order ID. Expected ORD followed by six digits."}

    orders = pd.read_csv(ORDERS_PATH)
    matches = orders[orders["order_id"] == order_id]

    if matches.empty:
        return {"error": f"Order {order_id} was not found."}

    order = matches.iloc[0]
    delay = int(order["actual_delivery_min"] - order["promised_eta_min"])

    return {
        "order_id": order["order_id"],
        "city": order["city"],
        "payment_mode": order["payment_mode"],
        "promised_delivery_min": int(order["promised_eta_min"]),
        "actual_delivery_min": int(order["actual_delivery_min"]),
        "delay_min": delay,
        "order_value_inr": float(order["order_value_inr"]),
        "membership_level": order["membership_level"]
    }


def check_delay_compensation(order_id):
    """Calculate late-delivery compensation according to policy P01."""

    details = get_order_details(order_id)

    if "error" in details:
        return details

    delay = details["delay_min"]

    if delay >= 60:
        amount = 100
    elif delay >= 30:
        amount = 50
    else:
        amount = 0

    return {
        "order_id": order_id,
        "delay_min": delay,
        "compensation_inr": amount,
        "policy_id": "P01"
    }



def predict_refund_risk(order_id):
    """Predict refund risk in an isolated XGBoost process."""

    if not isinstance(order_id, str) or not re.fullmatch(
        r"ORD\d{6}", order_id
    ):
        return {"error": "Invalid order ID."}

    orders = pd.read_csv(ORDERS_PATH)
    matches = orders[orders["order_id"] == order_id]

    if matches.empty:
        return {"error": f"Order {order_id} was not found."}

    segment_path = BASE_DIR / "data" / "processed" / "customer_segments.csv"
    customer_segments = pd.read_csv(segment_path)

    order_df = matches.merge(
        customer_segments,
        on="customer_id",
        how="left"
    )

    if order_df["segment"].isna().any():
        return {"error": f"No customer segment found for order {order_id}."}

    order_df["order_date"] = pd.to_datetime(order_df["order_date"])

    featured_df = build_features(order_df)

    # Pass only model features and the customer segment.
    row = featured_df.iloc[0].to_dict()

    payload = {}

    for key, value in row.items():
        if key in FEATURE_COLUMNS or key == "segment":
            if hasattr(value, "item"):
                value = value.item()
            payload[key] = value

    # Run XGBoost in a separate Python process.
    process = subprocess.run(
        [
            sys.executable,
            "-m",
            "src.refund_model_worker",
            json.dumps(payload)
        ],
        cwd=BASE_DIR,
        capture_output=True,
        text=True
    )

    if process.returncode != 0:
        return {
            "error": "Refund prediction worker failed.",
            "details": process.stderr.strip()
        }

    output_lines = process.stdout.strip().splitlines()

    if not output_lines:
        return {"error": "Refund prediction worker returned no output."}

    prediction = json.loads(output_lines[-1])

    return {
        "order_id": order_id,
        "risk_probability": prediction["refund_probability"],
        "high_risk": (
            prediction["refund_probability"] >= RISK_THRESHOLD
        ),
        "risk_threshold": RISK_THRESHOLD
    }


def search_policy(query):
    """Retrieve the three most relevant policy sections for a question.

    Uses pure cosine similarity on the section store (one chunk per policy),
    the same retrieval as answer() in src/llm.py. No keyword score is mixed in.
    """

    results = retrieve(
        query,
        k=3,
        store=str(BASE_DIR / "data" / "processed" / "policy_section_store.json")
    )

    return {
        "query": query,
        "results": results
    }
