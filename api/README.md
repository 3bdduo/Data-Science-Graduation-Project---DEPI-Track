# Segment prediction API

FastAPI service that returns the customer segment from three attributes.

## Input
| Field | Meaning |
|---|---|
| `recency` | Days since the customer's last purchase (0 to 3650) |
| `total_transactions` | Number of visits in the period (at least 1) |
| `total_spend` | Total amount spent in the period (0 or more) |

These are the three features the K-Means model was trained on (log transform, standardization, nearest centroid). Compute them the same way as in `sql/02_customer_view.sql`.

## Endpoints
| Method | Path | Description |
|---|---|---|
| GET | `/` | Service information |
| GET | `/docs` | Interactive API documentation |
| GET | `/health` | Status |
| GET | `/segments` | The 4 segments with size, share of spend and medians |
| GET | `/examples` | One real customer per segment, ready to send to `/predict` |
| POST | `/predict` | Segment of one customer |
| POST | `/predict/batch` | Segments of up to 1,000 customers |
| GET | `/customers/{household_key}` | Segment already assigned to an existing customer |

Example:

    curl -X POST http://127.0.0.1:8000/predict \
      -H "Content-Type: application/json" \
      -d '{"recency": 3, "total_transactions": 120, "total_spend": 3500}'

Response (shortened):

    {"cluster": 0, "segment_name": "Loyal High-Value", "second_closest_segment": "Recent Low-Mid Value",
     "border_distance": 0.473, "profile": {"customers": 887, "pct_of_spend": 67.4, ...}}

`border_distance` goes from 0 (on the border between the two closest segments) to 1 (far from it).

## Run locally
From the project root:

    pip install -r api/requirements.txt
    uvicorn api.main:app --reload

The API reads `models/segment_model.json`, `reports/segment_profiles.csv` and `data/results/customer_clusters.csv`. It uses numpy only, no scikit-learn or pickle.

If the clustering is re-run, regenerate the model file (needs scikit-learn and pandas):

    python api/export_model.py

## Tests
    python -m pytest api/tests       (needs: pip install pytest httpx)

`test_model.py` checks that the numpy model returns the same segment as the results file for all 2,500 customers. `test_api.py` calls every endpoint.

## Test the model
Open `/docs`, choose `POST /predict`, press "Try it out" and "Execute". The example values are already filled in. `GET /examples` returns one real customer per segment to paste into the request. The dashboard (`streamlit_app/`) has a "Try the model" tab that can call this API.

## Deploy
Docker image: `docker build -t segments-api .` then `docker run -p 8000:8000 segments-api`. Step-by-step hosting instructions for the API and the dashboard are in `docs/deployment/README.md`.
