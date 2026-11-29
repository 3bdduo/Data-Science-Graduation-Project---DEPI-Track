Segment prediction API
======================

A FastAPI service that returns the customer segment from three numbers: recency (days since the last purchase, 0 to 3650), total_transactions (visits in the period, at least 1) and total_spend (0 or more). These are the same three features the K-Means model was trained on, and they should be calculated the way sql/02_customer_view.sql does it.

Prediction applies log1p, standardizes with the saved mean and scale, and picks the nearest of the four cluster centers. It runs on numpy only, reading models/segment_model.json, so it needs no scikit-learn or pickle. It also reads reports/segment_profiles.csv and data/results/customer_clusters.csv.


Endpoints
---------

- GET / : service information.
- GET /docs : interactive documentation, where you can try the model.
- GET /health : status.
- GET /segments : the 4 segments with size, share of spend and medians.
- GET /examples : one real customer per segment (the one closest to the segment center), ready to send to /predict.
- POST /predict : segment of one customer.
- POST /predict/batch : segments of up to 1,000 customers.
- GET /customers/{household_key} : the segment already assigned to an existing customer.

Example:

    curl -X POST http://127.0.0.1:8000/predict \
      -H "Content-Type: application/json" \
      -d '{"recency": 3, "total_transactions": 120, "total_spend": 3500}'

The response (shortened) looks like this:

    {"cluster": 0, "segment_name": "Loyal High-Value", "second_closest_segment": "Recent Low-Mid Value",
     "border_distance": 0.473, "profile": {"customers": 887, "pct_of_spend": 67.4, ...}}

border_distance is the gap between the distances to the two closest centers divided by their sum. It goes from 0 (right on the border) to 1 (far from it). It exists because the segments overlap, so a customer near a border should not be read as a sure member of that segment.


Run it
------

From the project root:

    pip install -r api/requirements.txt
    uvicorn api.main:app --reload

If the clustering is run again, regenerate the model file (this needs scikit-learn and pandas):

    python api/export_model.py

Docker: docker build -t segments-api . then docker run -p 8000:8000 segments-api. Hosting steps are in docs/deployment/README.md.


Tests
-----

    python -m pytest api/tests       (needs: pip install pytest httpx)

test_model.py checks that the numpy model gives the same segment as the results file for all 2,500 customers, which is what proves the JSON export matches the trained pipeline. test_api.py calls every endpoint, including input validation.

The Streamlit dashboard has a Try the model tab that can call this API.
