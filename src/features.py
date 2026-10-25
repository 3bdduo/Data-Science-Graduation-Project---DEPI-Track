"""Cleaning + customer-level feature engineering (RFM and more)."""
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "retail.db"
OUT = ROOT / "data" / "processed" / "customer_features.csv"


def load_clean_sales() -> pd.DataFrame:
    with sqlite3.connect(DB_PATH) as con:
        df = pd.read_sql("SELECT * FROM v_sales", con, parse_dates=["invoice_date"])
    return df.drop_duplicates()


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    snapshot = df["invoice_date"].max() + pd.Timedelta(days=1)
    g = df.groupby("customer_id")
    feats = pd.DataFrame({
        "recency_days": (snapshot - g["invoice_date"].max()).dt.days,
        "frequency": g["invoice_no"].nunique(),
        "monetary": g["revenue"].sum(),
        "unique_products": g["stock_code"].nunique(),
        "total_units": g["quantity"].sum(),
        "tenure_days": (g["invoice_date"].max() - g["invoice_date"].min()).dt.days,
    })
    feats["avg_order_value"] = feats["monetary"] / feats["frequency"]
    feats["avg_basket_size"] = feats["total_units"] / feats["frequency"]
    return feats.round(2).reset_index()


def main() -> None:
    feats = build_features(load_clean_sales())
    OUT.parent.mkdir(parents=True, exist_ok=True)
    feats.to_csv(OUT, index=False)
    print(f"Saved {len(feats):,} customers -> {OUT}")


if __name__ == "__main__":
    main()
