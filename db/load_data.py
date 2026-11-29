"""
Loads the cleaned CSV files from data/processed into the MySQL tables.

Run from the project root, after sql/00_create_tables.sql:
    python db/load_data.py

The script stops if any target table already has rows, so the data cannot be
loaded twice by mistake. Run sql/00_create_tables.sql again to start over.
"""
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

from config import DATABASE, HOST, PASSWORD, USER

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"

engine = create_engine(f"mysql+pymysql://{USER}:{PASSWORD}@{HOST}/{DATABASE}")

# csv file -> table (households is filled by sql/01_keys.sql)
FILES = {
    "product": "products_clean",
    "hh_demographic": "demographics_clean",
    "campaign_desc": "campaign_desc_clean",
    "campaign_table": "campaign_table_clean",
    "coupon": "coupon_clean",
    "coupon_redempt": "coupon_redempt_clean",
    "transaction_data": "transactions_clean",
}

with engine.connect() as conn:
    for table in FILES:
        n = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
        if n:
            raise SystemExit(f"Table {table} already has {n:,} rows. "
                             "Run sql/00_create_tables.sql first.")

for table, csv_name in FILES.items():
    total = 0
    for chunk in pd.read_csv(PROCESSED / f"{csv_name}.csv", chunksize=100_000):
        chunk.columns = chunk.columns.str.lower()
        chunk.to_sql(table, engine, if_exists="append", index=False, chunksize=10_000)
        total += len(chunk)
    print(f"{table}: {total:,} rows loaded")
