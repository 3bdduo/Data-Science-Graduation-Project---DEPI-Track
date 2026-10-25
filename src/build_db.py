"""Load the raw Online Retail II file into a SQLite database (data/retail.db)."""
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR, DB_PATH = ROOT / "data" / "raw", ROOT / "data" / "retail.db"
SCHEMA = ROOT / "sql" / "01_schema.sql"


def read_raw() -> pd.DataFrame:
    xlsx = RAW_DIR / "online_retail_II.xlsx"
    csv = RAW_DIR / "online_retail_II.csv"
    if xlsx.exists():  # two sheets: 2009-2010 and 2010-2011
        sheets = pd.read_excel(xlsx, sheet_name=None)
        return pd.concat(sheets.values(), ignore_index=True)
    if csv.exists():
        return pd.read_csv(csv, encoding="latin-1")
    raise FileNotFoundError("Put online_retail_II.xlsx or .csv in data/raw/")


def main() -> None:
    df = read_raw().rename(columns={
        "Invoice": "invoice_no", "StockCode": "stock_code", "Description": "description",
        "Quantity": "quantity", "InvoiceDate": "invoice_date", "Price": "unit_price",
        "Customer ID": "customer_id", "Country": "country"})
    df["invoice_no"] = df["invoice_no"].astype(str)
    df["stock_code"] = df["stock_code"].astype(str)
    df["invoice_date"] = pd.to_datetime(df["invoice_date"]).dt.strftime("%Y-%m-%d %H:%M:%S")
    df["is_cancelled"] = df["invoice_no"].str.startswith("C").astype(int)

    customers = (df.dropna(subset=["customer_id"])
                   .drop_duplicates("customer_id")[["customer_id", "country"]]
                   .astype({"customer_id": int}))
    products = (df.dropna(subset=["description"]).sort_values("description")
                  .drop_duplicates("stock_code")[["stock_code", "description"]])
    orders = df.drop_duplicates("invoice_no")[["invoice_no", "customer_id", "invoice_date", "is_cancelled"]].copy()
    orders["customer_id"] = orders["customer_id"].astype("Int64")
    items = df[["invoice_no", "stock_code", "quantity", "unit_price"]]
    items = items[items["stock_code"].isin(set(df["stock_code"]))]
    products = pd.concat([products, pd.DataFrame({"stock_code": sorted(set(items.stock_code) - set(products.stock_code))})])

    DB_PATH.unlink(missing_ok=True)
    with sqlite3.connect(DB_PATH) as con:
        con.executescript(SCHEMA.read_text())
        customers.to_sql("customers", con, if_exists="append", index=False)
        products.to_sql("products", con, if_exists="append", index=False)
        orders.to_sql("orders", con, if_exists="append", index=False)
        items.to_sql("order_items", con, if_exists="append", index=False)
        con.executescript((ROOT / "sql" / "02_analysis_queries.sql").read_text().split("-- Q1")[0])
    print(f"DB built: {DB_PATH} | rows: {len(df):,}")


if __name__ == "__main__":
    main()
