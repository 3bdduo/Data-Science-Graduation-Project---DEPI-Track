Deployment
==========

Three things are deployed from the same GitHub repository: the prediction API, the Streamlit dashboard and a Next.js website. None of them needs the raw or processed transaction data. They read only small committed files: models/segment_model.json, the reports folder and data/results.

The model is stored as plain numbers in segment_model.json (scaler mean and scale, the four cluster centers, one example customer per segment) and the API predicts with numpy only. We did it this way so the API does not need scikit-learn or pickle files, which keeps the deployment small. The JSON is generated from the trained pipeline by python api/export_model.py.


API on Vercel
-------------

pyproject.toml at the repository root lists the dependencies (fastapi, pydantic, numpy) and the entry point api.main:app. vercel.json leaves notebooks, docs, SQL and the large data folders out of the deployment. Import the repository in Vercel, leave Root Directory empty and deploy. The root requirements file is named requirements-dev.txt on purpose, so that Vercel installs only the small list from pyproject.toml and not the notebook and dashboard libraries.

Any Docker host works too (Railway for example). The Dockerfile uses python 3.11, copies only the API code, the model JSON, the segment profiles and the customer assignments, and listens on the PORT variable (8000 by default).


Dashboard on Streamlit Community Cloud
--------------------------------------

Create an app from the repository with streamlit_app/app.py as the main file. Dependencies come from streamlit_app/requirements.txt. To let the Try the model tab call the deployed API, add API_URL = "https://your-api-url" under Advanced settings, Secrets. The tab then offers API next to Local model. Without the secret it uses the local model. There is also Dockerfile.streamlit for Docker hosting.


Website on Vercel
-----------------

Import the same repository as a second project and set Root Directory to web. The site has the model built in, so it needs no backend.


Running locally
---------------

    pip install -r requirements-dev.txt
    uvicorn api.main:app --reload          (http://127.0.0.1:8000/docs)
    streamlit run streamlit_app/app.py     (http://localhost:8501)

To point the dashboard at the local API, start the API first and set API_URL=http://127.0.0.1:8000 before running streamlit.


After deploying
---------------

Check the API with /health, /examples and a POST to /predict with recency 3, total_transactions 120 and total_spend 3500. You should get status ok, four examples and segment 0, Loyal High-Value. On the dashboard, all five tabs should load. In Try the model, choose an example and check the segment matches, then upload a small CSV with the columns recency, total_transactions and total_spend.


After a new clustering run
--------------------------

Run notebooks 03 and 04, then python api/export_model.py, then commit models/segment_model.json, data/results and reports and redeploy. The website has a copy of the model numbers in web/lib/model.js, so update that too.


If something breaks
-------------------

- ModuleNotFoundError: api in the dashboard means the app is not running from the repository root. The main file path must be streamlit_app/app.py and api/__init__.py must be there.
- FileNotFoundError for a CSV or JSON means the file is not committed. .gitignore only excludes data/raw, db/config.py and the two large transaction files.
- The dashboard cannot reach the API: API_URL should have no trailing path, and the API address should answer /health in a browser.
