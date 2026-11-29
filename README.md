# Customer Segmentation and Campaign Analytics

## Live Demo
- Dashboard: https://customer-segmentation-depi.streamlit.app
- API docs: https://data-science-graduation-project-dep.vercel.app/docs



Unsupervised customer segmentation on the Dunnhumby "The Complete Journey" retail data (2,500 households, 711 days). The pipeline cleans the transactions, builds customer-level features in SQL and pandas, clusters customers with K-Means and prepares the files for the insights and the dashboard.

## Project structure

    customer-segmentation/
      data/
        raw/          original Dunnhumby CSV files (not in the repository)
        processed/    cleaned tables, excluded rows
        exports/      customer_view_sql.csv, customer_department_view.csv
        features/     clustering features, scaled features, RFM segments
        results/      clusters, full results file, centroids, experiments
      scripts/        clean_data.py
      sql/            00 to 05 SQL scripts (MySQL)
      db/             load and export scripts, ER diagram
      notebooks/      02_eda_feature_engineering.ipynb, 03_clustering.ipynb, 04_cluster_insights.ipynb
      streamlit_app/  Streamlit dashboard (see streamlit_app/README.md)
      api/            FastAPI service for segment prediction (see api/README.md)
      Dockerfile, Dockerfile.streamlit, vercel.json, pyproject.toml   deployment (see docs/deployment/README.md)
      models/         kmeans_pipeline.pkl, selected_features.json
      reports/        cleaning reports, segment profiles, recommendations, figures
      docs/           one README per stage

## Stages

| Stage | Owner folder | Main output |
|---|---|---|
| 1. Cleaning | `scripts/`, `docs/cleaning/` | `data/processed/` |
| 2. Database | `sql/`, `db/`, `docs/database/` | `data/exports/` |
| 3. EDA and features | `notebooks/02_*`, `docs/eda_features/` | `data/features/` |
| 4. K-Means | `notebooks/03_*`, `docs/kmeans/` | `data/results/`, `models/` |
| 5. Cluster insights | `notebooks/04_*`, `docs/insights/` | `reports/segment_profiles.csv`, `reports/business_recommendations.md` |
| 6. Dashboard | `streamlit_app/` | Streamlit app |
| 7. API and deployment (optional extension) | `api/`, `docs/deployment/` | FastAPI service, `models/segment_model.json`, Dockerfiles |

## Run order
1. Put the raw CSV files in `data/raw/` and run `python scripts/clean_data.py`.
2. Create the database: run `sql/00_create_tables.sql`, then `python db/load_data.py`, then `sql/01_keys.sql`, `sql/02_customer_view.sql`, `sql/04_department_view.sql`, and `python db/export_views.py` (details in `docs/database/README.md`). The files in `data/exports/` are already included.
3. Run `notebooks/02_eda_feature_engineering.ipynb`.
4. Run `notebooks/03_clustering.ipynb`.
5. Run `notebooks/04_cluster_insights.ipynb`.
6. Run `python api/export_model.py` (writes `models/segment_model.json`).
7. Run the dashboard with `streamlit run streamlit_app/app.py` and the API with `uvicorn api.main:app`. Deployment steps are in `docs/deployment/README.md`.

Install the dependencies with `pip install -r requirements-dev.txt`. Notebooks are run from the `notebooks/` folder.

## Key files
- `data/results/customer_segments_results.csv`: one row per customer with all features, department shares, demographics, `cluster` and `segment_name`.
- `data/results/centroids.csv`: mean of each feature per cluster.
- `models/kmeans_pipeline.pkl`: model for the optional prediction API.
- `reports/segment_profiles.csv` and `reports/business_recommendations.md`: segment profiles and recommendations.
- `streamlit_app/app.py`: interactive dashboard. `api/main.py`: prediction API. `models/README.md`: model card.

## Result
K = 4 segments from `recency`, `total_transactions` and `total_spend` (log and scaling): Loyal High-Value (35% of customers, 67% of spend), Mid-Value Cooling (28%, 22%), Recent Low-Mid Value (21%, 9%) and Lapsing Low-Value (16%, 2%). Silhouette 0.32. See `docs/kmeans/README.md`. Segments differ in activity, coupon use and campaign reach, not in department mix, time of day or demographics. The analysis and recommendations are in `docs/insights/README.md`.

## Data notes
- `day` is a relative index, not a calendar date.
- Fuel, coupons, store supplies and miscellaneous transactions are excluded (8.5% of sales). They are listed in `data/processed/transactions_excluded.csv`.
- Demographics exist for 801 of 2,500 households. Use them to describe segments, not to build them.
- `data/processed/transactions_clean.csv` is large (163 MB) and is listed in `.gitignore`. Recreate it with `scripts/clean_data.py`.

## Project scope coverage
| Requirement | Where |
|---|---|
| Collect transaction data, create customer-level features | `data/raw/`, `sql/02_customer_view.sql`, `notebooks/02_*` |
| Cleaning, normalization, aggregation, EDA | `scripts/clean_data.py`, `notebooks/02_*`, `docs/cleaning/` |
| K-Means with different cluster configurations | `notebooks/03_clustering.ipynb` (6 feature sets, log or raw, K = 2 to 8, stability) |
| Profile and visualize each segment | `notebooks/04_cluster_insights.ipynb`, `reports/segment_profiles.csv`, `reports/figures/` |
| Dashboard for stakeholders | `streamlit_app/` |
| Business interpretation and recommendations | `reports/business_recommendations.md` |
| SQL scripts | `sql/` |
| GitHub repository | this repository |
| Optional: API returning the predicted segment | `api/` |
