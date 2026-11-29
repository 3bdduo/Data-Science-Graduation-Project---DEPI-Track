"""Data loading for the dashboard. No Streamlit code here."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

NUMERIC_FEATURES = {
    "total_spend": "Total spend",
    "total_transactions": "Visits",
    "recency": "Recency (days)",
    "avg_basket_value": "Basket value",
    "baskets_per_week": "Visits per week",
    "unique_products": "Distinct products",
    "coupons_redeemed": "Coupons redeemed",
    "campaigns_received": "Campaigns received",
    "disc_ratio": "Discount ratio",
    "dept_entropy": "Department variety",
}
DEMOGRAPHICS = {
    "age_desc": "Age", "income_desc": "Income", "marital_status": "Marital status",
    "homeowner_desc": "Homeowner", "household_size_desc": "Household size",
    "kid_category_desc": "Kids", "hh_comp_desc": "Household composition",
}
DEPT_COLUMNS = {"grocery_pct": "Grocery", "produce_pct": "Produce", "meat_pct": "Meat",
                "drug_gm_pct": "Drug GM", "deli_pct": "Deli", "other_pct": "Other"}
FIGURES = [
    ("insights_overview.png", "Customers and spend by segment"),
    ("insights_weekly_trend.png", "Weekly spend per customer"),
    ("insights_coupons_campaigns.png", "Coupons and campaigns"),
    ("insights_department_mix.png", "Department mix"),
    ("insights_demographics.png", "Demographics"),
]


def load_results():
    return pd.read_csv(ROOT / "data" / "results" / "customer_segments_results.csv")


def load_profiles():
    return pd.read_csv(ROOT / "reports" / "segment_profiles.csv")


def load_recommendations():
    return (ROOT / "reports" / "business_recommendations.md").read_text(encoding="utf-8")


def segment_names(res):
    return res.drop_duplicates("cluster").set_index("cluster")["segment_name"].sort_index().to_dict()
