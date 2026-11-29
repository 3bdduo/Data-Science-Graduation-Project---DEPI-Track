# Data quality and cleaning report

Dataset: Dunnhumby The Complete Journey. 2,500 households, days 1 to 711.
Raw files are never modified. Cleaned files are in `data/processed/`.

## Cleaning steps
| table | step | rows_before | rows_after | rows_affected | note |
|---|---|---|---|---|---|
| product | drop duplicate product_id | 92353 | 92353 | 0 |  |
| transactions | load + type casting | 2595732 | 2595732 | 0 |  |
| transactions | drop exact duplicates | 2595732 | 2595732 | 0 |  |
| transactions | exclude: zero_quantity | 2595732 | 2581266 | 14466 | sales value removed = 19.28 |
| transactions | exclude: non_merchandise | 2581266 | 2548569 | 32697 | sales value removed = 681,624.17 |
| transactions | flag zero-sales rows (kept) | 2548569 | 2548569 | 0 | 3,994 flagged |
| transactions | flag quantity outliers (> 23) (kept) | 2548569 | 2548569 | 0 | 247 flagged |
| demographics | drop duplicate household_key | 801 | 801 | 0 |  |
| demographics | map marital code A/B/U to Married/Single/Unknown | 801 | 801 | 0 |  |
| campaign_desc | type casting + duration_days | 30 | 30 | 0 |  |
| campaign_table | drop duplicates | 7208 | 7208 | 0 |  |
| coupon | drop exact duplicates | 124548 | 119384 | 5164 |  |
| coupon_redempt | drop exact duplicates | 2318 | 2318 | 0 |  |

## Excluded rows
Excluded rows are not deleted. They are saved in `data/processed/transactions_excluded.csv` with the reason.

| exclude_reason | rows | sales_value |
|---|---|---|
| non_merchandise | 32697 | 681624.17 |
| zero_quantity | 14466 | 19.28 |

Non-merchandise rows by department:

| department | rows | sales_value |
|---|---|---|
| KIOSK-GAS | 22059 | 544222.28 |
| MISC SALES TRAN | 5993 | 119960.04 |
| MISC. TRANS. | 2292 | 10678.69 |
| GROCERY | 1318 | 4564.23 |
| COUP/STR & MFG | 814 | 1027.72 |
| AUTOMOTIVE | 61 | 451.66 |
| COSMETICS | 46 | 313.24 |
| DRUG GM | 13 | 185.2 |
| GM MERCH EXP | 46 | 101.1 |
| CNTRL/STORE SUP | 18 | 49.05 |
| POSTAL CENTER | 20 | 24.01 |
| PHARMACY SUPPLY | 6 | 16.92 |
| RX | 1 | 12.0 |
| CHARITABLE CONT | 2 | 7.74 |
| MEAT-WHSE | 6 | 7.0 |
| PRODUCE | 1 | 2.29 |
| ELECT &PLUMBING | 1 | 1.0 |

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
| Demographics for 801 of 2,500 households | Kept as is, no imputation | Real coverage limit. Use for profiling only |

## Integrity checks
- rows after de-duplication = clean rows + excluded rows: PASS
- transactions.product_id in product: PASS
- no non-merchandise rows left in transactions: PASS
- no zero or negative quantity left: PASS
- no negative sales_value: PASS
- no duplicate rows in transactions: PASS
- demographics.household_key in transactions: PASS
- campaign_table.household_key in transactions: PASS
- campaign_table.campaign in campaign_desc: PASS
- coupon.campaign in campaign_desc: PASS
- coupon.product_id in product: PASS
- coupon_redempt.household_key in transactions: PASS
- coupon_redempt.campaign in campaign_desc: PASS

## Notes for the next steps
- `day` is a relative index (1 to 711), not a calendar date. `week_no` is consistent with `day`.
- Use `quantity` directly. There is no `quantity_clean` column.
- Households with 2 or fewer baskets: 10. They are kept.
- Demographics are available for 801 households only.
- `causal_data.csv` is not used.
