"""
Exports the two customer-level views to data/exports/.
Run from the project root after sql/02_customer_view.sql and sql/04_department_view.sql:
    python db/export_views.py
"""
from pathlib import Path

from db_utils import load_data, load_department_view

OUT = Path(__file__).resolve().parents[1] / "data" / "exports"
OUT.mkdir(parents=True, exist_ok=True)

customer = load_data()
department = load_department_view()
customer.to_csv(OUT / "customer_view_sql.csv", index=False)
department.to_csv(OUT / "customer_department_view.csv", index=False)
print("customer_view_sql.csv:", customer.shape)
print("customer_department_view.csv:", department.shape)
