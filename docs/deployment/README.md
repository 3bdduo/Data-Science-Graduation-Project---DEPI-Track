# Deployment

Two services are deployed from the same GitHub repository:

| Service | Code | Port variable | Public pages |
|---|---|---|---|
| API (FastAPI) | `api/`, `Dockerfile` | `PORT` | `/docs` (test the model), `/health`, `/predict` |
| Dashboard (Streamlit) | `streamlit_app/`, `Dockerfile.streamlit` | `PORT` | the dashboard, with a "Try the model" tab |

Both read small files that are committed to the repository: `models/segment_model.json`, `reports/` (profiles, recommendations, figures) and `data/results/`. They do not need `data/raw/` or `data/processed/`.

## Run locally
From the project root:

    pip install -r requirements-dev.txt
    uvicorn api.main:app --reload          # http://127.0.0.1:8000/docs
    streamlit run streamlit_app/app.py     # http://localhost:8501

To let the dashboard call the local API, start the API first, then:

    API_URL=http://127.0.0.1:8000 streamlit run streamlit_app/app.py        (Linux, macOS)
    set API_URL=http://127.0.0.1:8000 && streamlit run streamlit_app/app.py  (Windows cmd)

## Option 1: Render (both services, from `render.yaml`)
1. Push the repository to GitHub.
2. In Render choose New, Blueprint, and select the repository. It creates `segments-api` and `segments-dashboard` from `render.yaml`.
3. After the first deploy copy the public URL of `segments-api`. In `segments-dashboard`, Environment, set `API_URL` to that URL and redeploy the dashboard.
4. Free plans put a service to sleep when idle. The first request after a pause is slow.

If the blueprint is not used, create each service by hand as a Web Service with the Docker runtime and set the Dockerfile path to `./Dockerfile` (API) or `./Dockerfile.streamlit` (dashboard).

## Option 2: API on Railway or any Docker host
The `Dockerfile` listens on the port in `PORT` (8000 by default). Create a service from the repository, let it build the `Dockerfile`, and generate a public domain.

## Option 3: Dashboard on Streamlit Community Cloud
1. Push the repository to GitHub.
2. Create a new app, choose the repository and set the main file path to `streamlit_app/app.py`. Dependencies are read from `streamlit_app/requirements.txt`.
3. To test the model through the API, open Advanced settings, Secrets, and add:

        API_URL = "https://your-api-url"

   The "Try the model" tab then offers "API" next to "Local model". Without the secret the tab uses the local model.

## Checks after deploying
API (replace the address):

    curl https://your-api-url/health
    curl https://your-api-url/examples
    curl -X POST https://your-api-url/predict -H "Content-Type: application/json" \
      -d '{"recency": 3, "total_transactions": 120, "total_spend": 3500}'

Expected: `status ok`, four examples, and segment 0 "Loyal High-Value" for the last request.

Dashboard: all five tabs load. In "Try the model" choose an example, check the segment shown matches the example's segment, upload a small CSV with the columns `recency`, `total_transactions`, `total_spend`.

## After a new clustering run
1. Run `notebooks/03_clustering.ipynb` and `notebooks/04_cluster_insights.ipynb`.
2. Run `python api/export_model.py`.
3. Commit `models/segment_model.json`, `data/results/`, `reports/` and redeploy both services.

## Troubleshooting
- `ModuleNotFoundError: api` in the dashboard: the repository root must contain `api/__init__.py` and the app must run from the repository (main file path `streamlit_app/app.py`).
- `FileNotFoundError` for a CSV or JSON: the file is not committed. `.gitignore` excludes only `data/raw/*`, `db/config.py` and the two large transaction files.
- The dashboard cannot reach the API: check `API_URL` has no trailing path, and that the API address answers `/health` in a browser.
