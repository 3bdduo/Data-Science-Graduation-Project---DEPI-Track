"""
FastAPI service: predicts the customer segment from recency, visits and spend.

Run from the project root:
    uvicorn api.main:app --reload
Interactive docs (use "Try it out" to test the model): http://127.0.0.1:8000/docs
"""
import csv
from pathlib import Path
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from api.model import SegmentModel

ROOT = Path(__file__).resolve().parents[1]
model = SegmentModel(ROOT / "models" / "segment_model.json")


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


profiles = {}
for row in read_csv(ROOT / "reports" / "segment_profiles.csv"):
    profiles[int(row["cluster"])] = {
        "cluster": int(row["cluster"]),
        "segment_name": row["segment"],
        "customers": int(row["customers"]),
        "pct_customers": float(row["pct_customers"]),
        "pct_of_spend": float(row["pct_of_spend"]),
        "median_recency_days": float(row["median_recency_days"]),
        "median_visits": float(row["median_visits"]),
        "median_spend": float(row["median_spend"]),
    }
assignments = {int(r["household_key"]): r for r in read_csv(ROOT / "data" / "results" / "customer_clusters.csv")}

# Observed ranges in the training data (data/features/features_clustering.csv).
# Predictions outside them are extrapolations far from anything the model saw.
TRAINING_RANGES = {
    "recency": (0.0, 657.0),
    "total_transactions": (1.0, 1206.0),
    "total_spend": (8.17, 26210.81),
}


def range_warnings(c: "Customer") -> list:
    warnings = []
    for field, (lo, hi) in TRAINING_RANGES.items():
        v = getattr(c, field)
        if v < lo or v > hi:
            warnings.append(
                f"{field}={v} is outside the training range [{lo}, {hi}]; "
                "this segment is an extrapolation. Inputs should be measured over "
                "a similar period (about two years) as the training data."
            )
    return warnings

app = FastAPI(title="Customer Segmentation API",
              description="Predicts the customer segment (4 segments) from recency, visits and spend.",
              version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class Customer(BaseModel):
    recency: float = Field(..., ge=0, le=3650, description="Days since the customer's last purchase")
    total_transactions: float = Field(..., ge=1, le=100000, description="Number of visits (baskets) in the period")
    total_spend: float = Field(..., ge=0, le=10000000, description="Total amount spent in the period")

    model_config = {"json_schema_extra": {"example": {"recency": 3, "total_transactions": 120, "total_spend": 3500}}}


class Batch(BaseModel):
    customers: List[Customer] = Field(..., max_length=1000)


def predict(c: Customer):
    out = model.predict_one(**c.model_dump())
    out["profile"] = profiles.get(out["cluster"])
    out["warnings"] = range_warnings(c)
    return out


@app.get("/")
def root():
    return {"service": "Customer Segmentation API", "docs": "/docs", "health": "/health",
            "predict": "POST /predict", "examples": "/examples"}


@app.get("/health")
def health():
    return {"status": "ok", "features": model.features, "segments": len(model.names)}


@app.get("/segments")
def segments():
    return [profiles[k] for k in sorted(profiles)]


@app.get("/examples")
def examples():
    """One real customer per segment, ready to send to /predict."""
    return [{"cluster": k, "segment_name": model.names[k], **v} for k, v in sorted(model.examples.items())]


@app.post("/predict")
def predict_one(customer: Customer):
    return predict(customer)


@app.post("/predict/batch")
def predict_batch(batch: Batch):
    return [predict(c) for c in batch.customers]


@app.get("/customers/{household_key}")
def customer(household_key: int):
    row = assignments.get(household_key)
    if row is None:
        raise HTTPException(status_code=404, detail="household_key not found")
    return {"household_key": household_key, "cluster": int(row["cluster"]), "segment_name": row["segment_name"]}
