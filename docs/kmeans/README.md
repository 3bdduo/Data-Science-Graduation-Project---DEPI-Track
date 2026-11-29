# K-Means clustering

Notebook: `notebooks/03_clustering.ipynb` (run from the `notebooks/` folder, top to bottom).

## Inputs
- `data/features/features_clustering.csv` and `data/features/rfm_segments.csv` (EDA and features).
- `data/exports/customer_view_sql.csv` and `data/exports/customer_department_view.csv` (database), used to build the full results file.

## Outputs

| File | Description |
|---|---|
| `data/results/customer_clusters.csv` | `household_key`, `cluster`, `segment_name` |
| `data/results/customer_segments_results.csv` | One row per customer (2,500): customer_view, derived features, department shares, cluster and segment name |
| `data/results/centroids.csv` | Mean of each feature per cluster, original units |
| `data/results/experiments_summary.csv` | Every experiment: feature set, log or raw, K, inertia, silhouette, Davies-Bouldin, Calinski-Harabasz, smallest cluster |
| `models/kmeans_pipeline.pkl` | sklearn Pipeline: log1p, StandardScaler, KMeans |
| `models/selected_features.json` | Features, K, random state, cluster order and names |
| `reports/figures/` | `k_selection.png`, `pca_clusters.png`, `cluster_profiles.png`, `segments_summary_chart.png` |

## Method
- Features: `recency`, `total_transactions`, `total_spend`, log1p then StandardScaler.
- Experiments: 6 feature sets, with and without log, K = 2 to 8.
- Stability: ARI over 20 seeds and 20 random 80% subsamples.
- K choice rule (written in the notebook): K between 3 and 6, smallest cluster at least 5% of customers, silhouette within 0.02 of the best, subsample ARI at least 0.9, then the largest K that passes.
- Result: K = 4, silhouette 0.318, smallest cluster 410 customers, subsample ARI 0.91.

## Segments
Cluster 0 has the highest median spend, numbers go down from there.

| Cluster | Segment | Customers | Share of spend | Median recency (days) | Median visits | Median spend |
|---|---|---|---|---|---|---|
| 0 | Loyal High-Value | 887 (35%) | 67% | 2 | 146 | 4,712 |
| 1 | Mid-Value, Cooling | 688 (28%) | 22% | 18 | 65 | 2,025 |
| 2 | Recent Low-Mid Value | 515 (21%) | 9% | 3 | 49 | 1,155 |
| 3 | Lapsing Low-Value | 410 (16%) | 2% | 53 | 16 | 320 |

## Use the model on a new customer
`predict` returns the original cluster number, so map it with the same ordering used in the notebook (`relabel`, section 11 of the notebook). For a simple lookup, use `data/results/customer_clusters.csv` for existing customers.

## Limits
- Only three features drive the clusters. Coupons, departments and demographics are for describing the segments, not for building them.
- Silhouette is about 0.32 and the elbow curve is gradual, so the segments split a continuous range of activity. Neighboring segments overlap.
- Demographics exist for 801 customers only.

## Changes from the previous version
1. Log transform added. The previous run used skewed features directly (skewness 5.6 for recency and coupons_redeemed, -3.8 for tenure). Its K = 3 silhouette of 0.36 came from a cluster of 76 customers with extreme values. With log, the same features give a silhouette of 0.20, and the clusters are balanced.
2. Features changed to the recommended RFM set. The previous 8 features included `recency` and `tenure` (correlation -0.85), `total_spend` and `baskets_per_week` (0.70) and `coupons_redeemed` (83% zeros).
3. Experiments added: 6 feature sets, log or raw, K = 2 to 8, with 4 metrics, plus stability tests. Before, only K was changed.
4. The notebook now documents the K choice and the segment names, and all cells are run in order. The `Features_full.csv` input (an old version of the features) is replaced by `data/features/features_clustering.csv`.
5. Segment names come from the new profile. "Churned / At-Risk" was wrong for the old cluster 0: its minimum recency was 14 days and it held 74 of the 157 customers with recency of 100 days or more.
6. The model is saved as one pipeline (log, scaling, KMeans) instead of separate `scaler.pkl` and `kmeans.pkl`.
7. Added the PCA plot, the profile plots, the comparison with RFM segments and `customer_clusters.csv`. The comment in the old notebook saying the features were computed on the raw data was wrong; they matched the cleaned data.
