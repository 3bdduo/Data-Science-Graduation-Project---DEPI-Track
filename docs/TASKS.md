# Team Tasks (6 members)

## Decisions to settle in week 1
1. **Product categories:** Online Retail II has no category column. Options: (a) derive categories from `Description` keywords (e.g. CANDLE, BAG, MUG...), (b) skip the category filter, (c) switch to Olist which has categories. 
2. **Final feature list** for clustering (start: recency_days, frequency, monetary).
3. Agree on the file format of `customer_features.csv` (column names in `docs/data_dictionary.md`).

## 1. Team Lead + Business Analyst
- [ ] Business problem, KPIs, success criteria (`docs/business_problem.md`)
- [ ] Review PRs, keep README and repo structure updated
- [ ] Campaign recommendation per segment + estimated impact
- [ ] Final report + final presentation (`reports/`)

## 2. SQL Engineer
- [ ] Run and improve `src/build_db.py`, `sql/01_schema.sql`
- [ ] Derive `categories` table (decision #1)
- [ ] Analysis queries in `sql/02_analysis_queries.sql` (add 10+ queries)
- [ ] Notebook `01_sql_analysis.ipynb`, finalize data dictionary

## 3. Cleaning + Feature Engineer
- [ ] Missing/duplicate values, returns, outliers (notebook `02_cleaning.ipynb`)
- [ ] Extend `src/features.py` (RFM + AOV, product variety, favourite category, discount ratio if available)
- [ ] Log transform + scaling decision, deliver `customer_features.csv`

## 4. EDA + Visualization
- [ ] `03_eda.ipynb`: statistics, distributions, correlation heatmap, group-by
- [ ] Chart library (Plotly) reused by the dashboard and the report
- [ ] Radar/bar charts for segment comparison (with person 5)

## 5. ML Engineer
- [ ] `src/clustering.py`: K selection (Elbow, Silhouette, Davies-Bouldin), PCA visual
- [ ] Optionally compare with Hierarchical/DBSCAN
- [ ] MLflow experiments, save model in `models/`
- [ ] `05_profiling.ipynb`: segment profiles and business names (Champions, At-Risk, ...)

## 6. Dashboard Developer
- [ ] Extend `dashboard/app.py`: KPIs, segment distribution, filters (segment, country, period), comparison, downloadable customer table
- [ ] Deploy on Hugging Face Spaces
- [ ] (Optional) FastAPI `POST /predict-segment` in `api/`

## Timeline (~7 weeks to mid-December)
| Week | Goal |
|---|---|
| 1 | Dataset, problem definition, DB design, repo setup |
| 2 | Load data, cleaning, start EDA |
| 3 | Feature engineering + scaling |
| 4 | K-Means, choose K, MLflow |
| 5 | Profiling + dashboard |
| 6-7 | Recommendations, deployment, report, presentation, final review |
