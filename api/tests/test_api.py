# Needs: pip install pytest httpx   (run from the project root: pytest api/tests)
from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["segments"] == 4


def test_segments():
    r = client.get("/segments")
    assert r.status_code == 200 and len(r.json()) == 4


def test_root_and_examples():
    assert client.get("/").status_code == 200
    ex = client.get("/examples").json()
    assert len(ex) == 4
    for e in ex:
        r = client.post("/predict", json={k: e[k] for k in ("recency", "total_transactions", "total_spend")})
        assert r.json()["cluster"] == e["cluster"]


def test_predict():
    r = client.post("/predict", json={"recency": 3, "total_transactions": 120, "total_spend": 3500})
    assert r.status_code == 200
    assert r.json()["cluster"] == 0 and r.json()["segment_name"] == "Loyal High-Value"
    assert r.json()["warnings"] == []


def test_predict_outside_training_range_warns():
    r = client.post("/predict", json={"recency": 3, "total_transactions": 120, "total_spend": 100000})
    assert r.status_code == 200
    assert any("total_spend" in w for w in r.json()["warnings"])
    # in-range extreme of the same field does not warn
    r = client.post("/predict", json={"recency": 3, "total_transactions": 120, "total_spend": 26000})
    assert r.json()["warnings"] == []


def test_predict_validation():
    r = client.post("/predict", json={"recency": -1, "total_transactions": 120, "total_spend": 3500})
    assert r.status_code == 422


def test_batch():
    body = {"customers": [{"recency": 3, "total_transactions": 120, "total_spend": 3500},
                          {"recency": 60, "total_transactions": 10, "total_spend": 200}]}
    r = client.post("/predict/batch", json=body)
    assert [x["cluster"] for x in r.json()] == [0, 3]


def test_customer_lookup():
    assert client.get("/customers/1").status_code == 200
    assert client.get("/customers/999999").status_code == 404
