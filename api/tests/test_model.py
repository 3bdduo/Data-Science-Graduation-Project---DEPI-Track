import numpy as np
import pandas as pd
from pathlib import Path

from api.model import SegmentModel

ROOT = Path(__file__).resolve().parents[2]
model = SegmentModel(ROOT / "models" / "segment_model.json")


def test_matches_results_file_for_all_customers():
    feat = pd.read_csv(ROOT / "data" / "features" / "features_clustering.csv")
    final = pd.read_csv(ROOT / "data" / "results" / "customer_clusters.csv")
    labels, _ = model.predict(feat[model.features].values)
    expected = feat[["household_key"]].merge(final, on="household_key")["cluster"].values
    assert (labels == expected).all()


def test_typical_customers():
    assert model.predict_one(recency=3, total_transactions=120, total_spend=3500)["cluster"] == 0
    assert model.predict_one(recency=60, total_transactions=10, total_spend=200)["cluster"] == 3


def test_segment_names():
    out = model.predict_one(recency=2, total_transactions=146, total_spend=4712)
    assert out["segment_name"] == "Loyal High-Value"
