# Data Dictionary

## Raw file: Online Retail II (UCI)
| Column | Type | Description |
|---|---|---|
| Invoice | text | Invoice number. Starts with `C` = cancellation |
| StockCode | text | Product code |
| Description | text | Product name |
| Quantity | int | Units per line (negative for returns) |
| InvoiceDate | datetime | Date/time of the invoice |
| Price | float | Unit price (GBP) |
| Customer ID | float | Customer identifier (many missing) |
| Country | text | Customer country |

## Database tables (`sql/01_schema.sql`)
customers, categories, products, orders, order_items - see schema file.
> The raw dataset has **no category column**; `categories` is derived (see `docs/TASKS.md`, decision #1).

## Customer features (`data/processed/customer_features.csv`)
| Column | Meaning |
|---|---|
| recency_days | Days since last purchase (relative to snapshot date) |
| frequency | Number of distinct orders |
| monetary | Total spend |
| avg_order_value | monetary / frequency |
| unique_products | Number of distinct products bought |
| avg_basket_size | Mean units per order |
| tenure_days | Days between first and last purchase |
