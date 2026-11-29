"""
clean_data.py
Cleans the Dunnhumby "The Complete Journey" tables and writes the cleaned
tables, the excluded rows (with the reason) and the cleaning reports.

Input : data/raw/*.csv        (never modified)
Output: data/processed/*.csv  cleaned tables + transactions_excluded.csv
        reports/cleaning_log.csv, reports/data_quality_checks.csv,
        reports/data_quality_report.md

Run from the project root:
    python scripts/clean_data.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
REP = ROOT / "reports"
OUT.mkdir(parents=True, exist_ok=True)
REP.mkdir(parents=True, exist_ok=True)

# Non-merchandise products (fuel, coupons, store supplies, miscellaneous
# transactions). They are matched on the exact department / commodity name,
# not on keywords, so real food such as "CRACKERS/MISC BKD FD" is kept.
NON_MERCH_DEPTS = {
    "KIOSK-GAS", "MISC SALES TRAN", "MISC. TRANS.", "COUP/STR & MFG",
    "CNTRL/STORE SUP", "CHARITABLE CONT", "POSTAL CENTER", "GM MERCH EXP",
    "UNKNOWN",
}
NON_MERCH_COMMODITIES = {
    "COUPON/MISC ITEMS", "COUPONS/STORE & MFG", "COUPON", "FUEL",
    "NO COMMODITY DESCRIPTION", "MISCELLANEOUS(CORP USE ONLY)",
}
QTY_OUTLIER_PCT = 0.9999  # quantities above this percentile are flagged, not removed

log = []      # one row per cleaning step
checks = []   # one row per quality / integrity check


def step(table, name, before, after, note=""):
    log.append({"table": table, "step": name, "rows_before": before,
                "rows_after": after, "rows_affected": before - after, "note": note})
    print(f"[{table}] {name}: {before:,} -> {after:,} {note}")


def check(name, value):
    checks.append({"check": name, "value": value})
    print(f"   check: {name}: {value}")


def read(name):
    df = pd.read_csv(RAW / name, dtype=str, keep_default_na=False)
    df.columns = [c.strip().lower() for c in df.columns]
    for c in df.columns:
        df[c] = df[c].str.strip()
    return df


# ---------------------------------------------------------------- product
pr = read("product.csv")
pr["product_id"] = pr.product_id.astype("int64")
pr["manufacturer"] = pr.manufacturer.astype("int64")
for c in ["department", "commodity_desc", "sub_commodity_desc"]:
    pr[c] = pr[c].str.upper().replace("", "UNKNOWN")
pr["curr_size_of_product"] = pr.curr_size_of_product.replace("", np.nan)
b = len(pr)
pr = pr.drop_duplicates("product_id")
step("product", "drop duplicate product_id", b, len(pr))
pr["is_non_merch"] = (pr.department.isin(NON_MERCH_DEPTS)
                      | pr.commodity_desc.isin(NON_MERCH_COMMODITIES)).astype("int8")
check("non-merchandise products", int(pr.is_non_merch.sum()))
non_merch_ids = set(pr.loc[pr.is_non_merch == 1, "product_id"])

# ----------------------------------------------------------- transactions
tx = read("transaction_data.csv")
n_raw = len(tx)
int_cols = ["household_key", "basket_id", "day", "product_id", "quantity",
            "store_id", "trans_time", "week_no"]
float_cols = ["sales_value", "retail_disc", "coupon_disc", "coupon_match_disc"]
tx[int_cols] = tx[int_cols].astype("int64")
tx[float_cols] = tx[float_cols].astype("float64")
step("transactions", "load + type casting", n_raw, len(tx))

b = len(tx)
tx = tx.drop_duplicates()
step("transactions", "drop exact duplicates", b, len(tx))
n_after_dedup = len(tx)

check("rows with negative quantity or sales_value",
      int(((tx.quantity < 0) | (tx.sales_value < 0)).sum()))

excluded = []


def exclude(mask, reason):
    global tx
    b = len(tx)
    part = tx[mask].copy()
    part["exclude_reason"] = reason
    excluded.append(part)
    tx = tx[~mask].copy()
    step("transactions", f"exclude: {reason}", b, len(tx),
         f"sales value removed = {part.sales_value.sum():,.2f}")


exclude(tx.quantity <= 0, "zero_quantity")
exclude(tx.product_id.isin(non_merch_ids), "non_merchandise")

# Zero-sales rows with quantity > 0 are free or fully-couponed items. They are
# real purchases, so they are kept and flagged.
tx["is_zero_sales"] = (tx.sales_value == 0).astype("int8")
step("transactions", "flag zero-sales rows (kept)", len(tx), len(tx),
     f"{int(tx.is_zero_sales.sum()):,} flagged")

# Quantities above the 99.99th percentile are flagged and kept.
q_cut = tx.quantity.quantile(QTY_OUTLIER_PCT)
tx["is_qty_outlier"] = (tx.quantity > q_cut).astype("int8")
step("transactions", f"flag quantity outliers (> {q_cut:.0f}) (kept)", len(tx), len(tx),
     f"{int(tx.is_qty_outlier.sum()):,} flagged")

tx["trans_hour"] = (tx.trans_time // 100).astype("int8")
assert tx.trans_hour.between(0, 23).all()
tx = tx.sort_values(["household_key", "day", "basket_id"]).reset_index(drop=True)

check("max quantity after cleaning", int(tx.quantity.max()))
check("max sales_value after cleaning", float(tx.sales_value.max()))
check("clean transaction rows", len(tx))
check("households in clean transactions", int(tx.household_key.nunique()))
check("day range", f"{tx.day.min()}-{tx.day.max()}")

# ----------------------------------------------------------- demographics
dm = read("hh_demographic.csv")
n0 = len(dm)
dm["household_key"] = dm.household_key.astype("int64")
dm["marital_status"] = dm.marital_status_code.map({"A": "Married", "B": "Single", "U": "Unknown"})
b = len(dm)
dm = dm.drop_duplicates("household_key")
step("demographics", "drop duplicate household_key", b, len(dm))
dm = dm.drop(columns=["marital_status_code"])
cols = ["household_key", "age_desc", "marital_status", "income_desc", "homeowner_desc",
        "hh_comp_desc", "household_size_desc", "kid_category_desc"]
dm = dm[cols].sort_values("household_key").reset_index(drop=True)
step("demographics", "map marital code A/B/U to Married/Single/Unknown", n0, len(dm))

# ------------------------------------------------------ campaigns / coupons
cd = read("campaign_desc.csv")
cd[["campaign", "start_day", "end_day"]] = cd[["campaign", "start_day", "end_day"]].astype("int64")
assert (cd.start_day <= cd.end_day).all()
cd["duration_days"] = cd.end_day - cd.start_day + 1
cd = cd.sort_values("campaign").reset_index(drop=True)
step("campaign_desc", "type casting + duration_days", len(cd), len(cd))

ct = read("campaign_table.csv")
ct[["household_key", "campaign"]] = ct[["household_key", "campaign"]].astype("int64")
b = len(ct)
ct = ct.drop_duplicates(["household_key", "campaign"])
step("campaign_table", "drop duplicates", b, len(ct))
ct = ct.sort_values(["household_key", "campaign"]).reset_index(drop=True)

cp = read("coupon.csv")
cp[["coupon_upc", "product_id", "campaign"]] = cp[["coupon_upc", "product_id", "campaign"]].astype("int64")
b = len(cp)
cp = cp.drop_duplicates()
step("coupon", "drop exact duplicates", b, len(cp))
cp = cp.reset_index(drop=True)

cr = read("coupon_redempt.csv")
cr[["household_key", "day", "coupon_upc", "campaign"]] = cr[["household_key", "day", "coupon_upc", "campaign"]].astype("int64")
b = len(cr)
cr = cr.drop_duplicates()
step("coupon_redempt", "drop exact duplicates", b, len(cr))
cr = cr.sort_values(["household_key", "day"]).reset_index(drop=True)

# -------------------------------------------------------------- integrity
tx_hh = set(tx.household_key)
n_excluded = sum(len(e) for e in excluded)
integrity = {
    "rows after de-duplication = clean rows + excluded rows": n_after_dedup == len(tx) + n_excluded,
    "transactions.product_id in product": bool(tx.product_id.isin(pr.product_id).all()),
    "no non-merchandise rows left in transactions": bool(not tx.product_id.isin(non_merch_ids).any()),
    "no zero or negative quantity left": bool((tx.quantity > 0).all()),
    "no negative sales_value": bool((tx.sales_value >= 0).all()),
    "no duplicate rows in transactions": bool(not tx.duplicated().any()),
    "demographics.household_key in transactions": bool(dm.household_key.isin(tx_hh).all()),
    "campaign_table.household_key in transactions": bool(ct.household_key.isin(tx_hh).all()),
    "campaign_table.campaign in campaign_desc": bool(ct.campaign.isin(cd.campaign).all()),
    "coupon.campaign in campaign_desc": bool(cp.campaign.isin(cd.campaign).all()),
    "coupon.product_id in product": bool(cp.product_id.isin(pr.product_id).all()),
    "coupon_redempt.household_key in transactions": bool(cr.household_key.isin(tx_hh).all()),
    "coupon_redempt.campaign in campaign_desc": bool(cr.campaign.isin(cd.campaign).all()),
}
for k, v in integrity.items():
    check(k, "PASS" if v else "FAIL")
check("households with demographics", int(dm.household_key.nunique()))
check("households without demographics", len(tx_hh) - int(dm.household_key.nunique()))
check("households with 2 or fewer baskets",
      int((tx.groupby("household_key").basket_id.nunique() <= 2).sum()))
assert all(integrity.values()), "integrity check failed"

# ------------------------------------------------------------------ save
outputs = {
    "transactions_clean.csv": tx, "products_clean.csv": pr, "demographics_clean.csv": dm,
    "campaign_desc_clean.csv": cd, "campaign_table_clean.csv": ct,
    "coupon_clean.csv": cp, "coupon_redempt_clean.csv": cr,
}
for name, df in outputs.items():
    df.to_csv(OUT / name, index=False)
exc = pd.concat(excluded)
exc.to_csv(OUT / "transactions_excluded.csv", index=False)
pd.DataFrame(log).to_csv(REP / "cleaning_log.csv", index=False)
pd.DataFrame(checks).to_csv(REP / "data_quality_checks.csv", index=False)

# ---------------------------------------------------------------- report
exc_summary = (exc.groupby("exclude_reason")
               .agg(rows=("sales_value", "size"), sales_value=("sales_value", "sum")).round(2))
nm_dept = (exc[exc.exclude_reason == "non_merchandise"]
           .merge(pr[["product_id", "department"]], on="product_id")
           .groupby("department")
           .agg(rows=("sales_value", "size"), sales_value=("sales_value", "sum")).round(2)
           .sort_values("sales_value", ascending=False))


def md_table(df):
    d = df if isinstance(df.index, pd.RangeIndex) else df.reset_index()
    head = ("| " + " | ".join(map(str, d.columns)) + " |\n|"
            + "|".join(["---"] * len(d.columns)) + "|\n")
    return head + "\n".join("| " + " | ".join(str(v) for v in r) + " |" for r in d.values)


report = f"""# Data quality and cleaning report

Dataset: Dunnhumby The Complete Journey. {len(tx_hh):,} households, days {tx.day.min()} to {tx.day.max()}.
Raw files are never modified. Cleaned files are in `data/processed/`.

## Cleaning steps
{md_table(pd.DataFrame(log))}

## Excluded rows
Excluded rows are not deleted. They are saved in `data/processed/transactions_excluded.csv` with the reason.

{md_table(exc_summary)}

Non-merchandise rows by department:

{md_table(nm_dept)}

## Decisions
| Issue | Decision | Reason |
|---|---|---|
| Rows with quantity = 0 | Excluded | No actual purchase |
| Non-merchandise products (fuel, coupons, store supplies, miscellaneous transactions) | Excluded | They are not customer purchases and distort spend, basket size and frequency. Matched on exact department / commodity names so real food is kept |
| Rows with sales_value = 0 and quantity > 0 | Kept, `is_zero_sales` = 1 | Free or fully-couponed items are real purchases |
| Quantity above the 99.99th percentile | Kept, `is_qty_outlier` = 1 | Large quantities of real products are valid. Use the flag if needed |
| Exact duplicate coupon rows | Dropped | Pure duplicates |
| Blank department / commodity in product | Set to UNKNOWN | Avoid empty categories |
| Blank product size | Set to NaN | Missing in the source |
| Marital status A / B / U | Mapped to Married / Single / Unknown | Readability |
| Demographics for 801 of {len(tx_hh):,} households | Kept as is, no imputation | Real coverage limit. Use for profiling only |

## Integrity checks
{chr(10).join('- ' + k + ': ' + ('PASS' if v else 'FAIL') for k, v in integrity.items())}

## Notes for the next steps
- `day` is a relative index (1 to 711), not a calendar date. `week_no` is consistent with `day`.
- Use `quantity` directly. There is no `quantity_clean` column.
- Households with 2 or fewer baskets: {int((tx.groupby('household_key').basket_id.nunique() <= 2).sum())}. They are kept.
- Demographics are available for 801 households only.
- `causal_data.csv` is not used.
"""
(REP / "data_quality_report.md").write_text(report, encoding="utf-8")
print("done")
