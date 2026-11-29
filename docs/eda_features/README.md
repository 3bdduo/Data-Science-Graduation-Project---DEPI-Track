# EDA and feature engineering

Notebook: `notebooks/02_eda_feature_engineering.ipynb` (run from the `notebooks/` folder, top to bottom).

## Inputs
- `data/exports/customer_view_sql.csv` and `data/exports/customer_department_view.csv` (database).
- `data/processed/transactions_clean.csv`, `products_clean.csv`, `campaign_desc_clean.csv`, `campaign_table_clean.csv`, `coupon_redempt_clean.csv` (cleaning).

## Outputs (`data/features/`)

| File | For | Description |
|---|---|---|
| `features_clustering.csv` | clustering | 17 behavioral features per customer, original values, no NaN |
| `features_clustering_scaled.csv` | clustering | Same features after log1p (skewness > 1) and StandardScaler |
| `feature_recommendations.csv` | clustering | Skewness, log need, most correlated feature and a note per feature |
| `rfm_segments.csv` | clustering, insights | R, F, M scores (1-4) and an RFM segment per customer |

## Features
The 13 behavioral features from `customer_view` plus 4 derived from the transactions:

| Feature | Definition |
|---|---|
| `coupon_discount_amount`, `coupon_match_discount_amount` | Absolute value of the (negative) discount totals |
| `baskets_per_week` | total_transactions / weeks between the first and last purchase |
| `active_span_days` | Days from the first to the last purchase (+1). Correlated with recency (-0.58 after log, -0.84 on the raw values) |
| `dept_entropy` | Entropy (natural log) of the spend share per department |
| `disc_ratio` | Total discounts (retail, coupon, coupon match) / (sales + discounts) |

`last_purchase_day` is dropped (same information as `recency`). Demographics are not used for clustering (801 of 2,500 customers).

## Recommended features for K-Means
`recency`, `total_transactions`, `total_spend`.

The notebook compares six candidate sets after log and scaling (Hopkins statistic and silhouette for K = 2 to 6). The RFM set has the highest silhouette at every K and a Hopkins of 0.89. The other features are used to describe the clusters. Details and numbers are in section 10 of the notebook.

## Other sections in the notebook
- Distributions, outliers (IQR), correlations before and after log.
- RFM segments (quartile scores).
- Department mix per customer and per RFM segment.
- Time analysis: baskets by hour, spend per week, spend by day index.
- Campaign effect: spend during each campaign against the same number of days before it, for targeted and other households. It is descriptive, targeting is not random.
- Key insights, generated from the data.

## Changes from the previous version
1. Re-run on the corrected data (non-merchandise rows excluded). All numbers in the notebook text were updated; the text is generated from the computed values.
2. The recommended feature set changed. The previous 4 features (`recency`, `total_transactions`, `avg_basket_value`, `coupon_discount_amount`) give a mean silhouette of 0.22 for K = 3 to 5. The RFM set gives 0.31. The comparison table was added to the notebook.
3. Added the 4 derived features (`baskets_per_week`, `active_span_days`, `dept_entropy`, `disc_ratio`). They were used in the clustering notebook but no file produced them.
4. Added the time analysis and campaign effect sections, and a cluster tendency check (Hopkins and silhouette per candidate set).
5. The recommendation notes are computed from the correlations instead of typed numbers.
6. Fixed the note about `total_items` (the quantities are no longer missing) and the "3 scores from 1 to 4" wording in the RFM section.
7. Paths follow the project layout (`../data/exports/`, `../data/processed/`, `../data/features/`). `messages_to_send.md` and `README_section.md` were removed from the delivery; this file replaces them.
