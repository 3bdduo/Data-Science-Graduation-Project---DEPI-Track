# Customer Segmentation & Campaign Analytics

> Capstone project - **Digital Egypt Pioneers Initiative (DEPI)** - IBM AI & Data Science (Data Scientist track)

## 1. Business Problem
The company treats all customers the same although their purchasing behaviour differs a lot.
Marketing needs meaningful **customer segments** to run differentiated campaigns.

**Goal:** use unsupervised learning (K-Means) on transaction data to discover customer groups,
profile them, and recommend a campaign for each segment.

## 2. Dataset
**Online Retail II (UCI)** - ~1M transactions of a UK online retailer (2009-2011).
Place the raw file in `data/raw/` (not committed). See `docs/data_dictionary.md`.

## 3. Project Pipeline (CRISP-DM)
| Phase | What we do | Where |
|---|---|---|
| Business understanding | Problem, KPIs, success criteria | `docs/` |
| Data understanding | SQLite DB + SQL queries + EDA | `sql/`, `notebooks/` |
| Data preparation | Cleaning, RFM & feature engineering, scaling | `src/`, `notebooks/` |
| Modeling | K-Means, choose K, PCA | `src/clustering.py` |
| Evaluation | Elbow, Silhouette, Davies-Bouldin, profiling | `notebooks/`, `outputs/` |
| Deployment | Plotly Dash dashboard on Hugging Face Spaces | `dashboard/` |
| (Optional) API | FastAPI `POST /predict-segment` | `api/` |

## 4. Repository Structure
```
data/raw/            original data (git-ignored)
data/processed/      cleaned data + customer_features.csv + customer_segments.csv
sql/                 schema + analysis queries
src/                 build_db.py, features.py, clustering.py
notebooks/           01_sql_analysis, 02_cleaning, 03_eda, 04_clustering, 05_profiling
models/              saved scaler + kmeans (joblib)
dashboard/           Plotly Dash app
api/                 FastAPI app (optional)
reports/             final report + presentation
docs/                data dictionary, tasks, git workflow
outputs/             figures and tables
```

## 5. How to Run
```bash
pip install -r requirements.txt
python src/build_db.py        # raw data -> data/retail.db (SQLite)
python src/features.py        # cleaning + RFM -> data/processed/customer_features.csv
python src/clustering.py      # K-Means + MLflow -> models/ + customer_segments.csv
mlflow ui                     # view experiments
python dashboard/app.py       # run dashboard
```

## 6. Team
| Member | Role |
|---|---|
| _name_ | Team Lead + Business Analyst |
| _name_ | SQL Engineer |
| _name_ | Cleaning + Feature Engineer |
| _name_ | EDA + Visualization |
| _name_ | ML Engineer |
| _name_ | Dashboard Developer |

## 7. Results
_To be filled: chosen K, segment profiles, dashboard link, key recommendations._

## License
MIT
