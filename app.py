
"""FastAPI application for Swiggy Care Copilot."""

import json
import subprocess
import sys
from pathlib import Path
from typing import Annotated
from datetime import date

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.agent import run_agent
from src.memory import Memory
from src.predict import MODEL_VERSION, RISK_THRESHOLD
from src.text import classify_ticket


BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="Swiggy Care Copilot API",
    description="Refund risk prediction, ticket triage and customer support.",
    version="1.0.0",
)

# Keep one conversation memory per customer session.
sessions = {}


# --------------------------------------------------
# REQUEST MODELS
# --------------------------------------------------

class PredictRiskRequest(BaseModel):
    """Validated cleaned-order fields required for risk prediction."""

    model_config = ConfigDict(extra="forbid")

    order_id: str = Field(pattern=r"^ORD\d{6}$")
    customer_id: str = Field(min_length=1)
    order_date: date

    order_hour: int = Field(ge=0, le=23)
    city: str = Field(min_length=1)
    city_tier: str = Field(min_length=1)
    cuisine_category: str = Field(min_length=1)
    membership_level: str = Field(min_length=1)
    payment_mode: str = Field(min_length=1)
    weather: str = Field(min_length=1)

    items_count: int = Field(gt=0)
    order_value_inr: float = Field(gt=0)
    delivery_distance_km: float = Field(ge=0)
    promised_eta_min: int = Field(gt=0)
    actual_delivery_min: int = Field(ge=0)
    restaurant_rating: float = Field(ge=0, le=5)
    customer_age: float = Field(gt=0)
    customer_tenure_days: int = Field(ge=0)
    orders_last_90d: int = Field(ge=0)
    avg_order_value_inr: float = Field(ge=0)
    is_high_value_order: bool

    @field_validator(
        "order_id",
        "customer_id",
        "city",
        "city_tier",
        "cuisine_category",
        "membership_level",
        "payment_mode",
        "weather",
    )
    @classmethod
    def reject_blank_strings(cls, value):
        if not value.strip():
            raise ValueError("This field cannot be blank.")
        return value.strip()


class TriageRequest(BaseModel):
    """Customer ticket for classification."""

    model_config = ConfigDict(extra="forbid")

    ticket_text: str = Field(min_length=1)

    @field_validator("ticket_text")
    @classmethod
    def validate_ticket_text(cls, value):
        if not value.strip():
            raise ValueError("Ticket text cannot be blank.")
        return value.strip()


class AskRequest(BaseModel):
    """Customer message associated with a conversation session."""

    model_config = ConfigDict(extra="forbid")

    message: str = Field(min_length=1)
    session_id: str = Field(min_length=1)

    @field_validator("message", "session_id")
    @classmethod
    def reject_blank_values(cls, value):
        if not value.strip():
            raise ValueError("This field cannot be blank.")
        return value.strip()


# --------------------------------------------------
# GET /health
# --------------------------------------------------

@app.get("/health")
def health():
    """Return API status and active model version."""

    return {
        "status": "ok",
        "model_version": MODEL_VERSION,
    }


# --------------------------------------------------
# POST /predict-risk
# --------------------------------------------------

@app.post("/predict-risk")
def predict_risk(request: PredictRiskRequest):
    """Predict refund risk using an isolated XGBoost worker."""

    payload = request.model_dump(mode="json")

    try:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "src.refund_model_worker",
                json.dumps(payload),
            ],
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )

        if result.returncode != 0:
            raise HTTPException(
                status_code=422,
                detail="Prediction could not be completed. Check the order and customer details.",
            )

        prediction = json.loads(result.stdout.strip().splitlines()[-1])

        return {
            "order_id": request.order_id,
            "refund_probability": prediction["refund_probability"],
            "risk_threshold": RISK_THRESHOLD,
            "high_risk": (
                prediction["refund_probability"] >= RISK_THRESHOLD
            ),
        }

    except subprocess.TimeoutExpired:
        raise HTTPException(
            status_code=504,
            detail="Prediction worker timed out.",
        )

    except HTTPException:
        raise

    except (ValueError, KeyError, IndexError, json.JSONDecodeError):
        raise HTTPException(
            status_code=500,
            detail="Unable to process the prediction result.",
        )


# --------------------------------------------------
# POST /triage
# --------------------------------------------------

@app.post("/triage")
def triage(request: TriageRequest):
    """Classify a customer support ticket."""

    try:
        category, confidence = classify_ticket(request.ticket_text)

        return {
            "category": category,
            "confidence": float(confidence),
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Ticket classification failed.",
        )


# --------------------------------------------------
# POST /ask
# --------------------------------------------------

@app.post("/ask")
def ask(request: AskRequest):
    """Answer a customer message using persistent session memory."""

    try:
        if request.session_id not in sessions:
            sessions[request.session_id] = Memory()

        session = sessions[request.session_id]

        result = run_agent(
            request.message,
            session=session,
        )

        return {
            "session_id": request.session_id,
            "response": result["response"],
            "category": result["category"],
            "confidence": result["confidence"],
            "trace": result["trace"],
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to process the customer message.",
        )
