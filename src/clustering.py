"""Scale features, search K, log experiments to MLflow, save model + segments."""
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import davies_bouldin_score, silhouette_score
from sklearn.preprocessing import StandardScaler

try:
    import mlflow
except ImportError:  # MLflow is optional at runtime
    mlflow = None

ROOT = Path(__file__).resolve().parents[1]
FEATURES = ["recency_days", "frequency", "monetary"]  # extend with more columns later
K_RANGE = range(2, 11)


def prepare(df: pd.DataFrame):
    X = np.log1p(df[FEATURES])                # reduce skewness
    scaler = StandardScaler().fit(X)
    return scaler.transform(X), scaler


def main(k_final: int | None = None) -> None:
    df = pd.read_csv(ROOT / "data" / "processed" / "customer_features.csv")
    X, scaler = prepare(df)
    results = []
    for k in K_RANGE:
        km = KMeans(n_clusters=k, n_init=10, random_state=42).fit(X)
        m = dict(k=k, inertia=km.inertia_,
                 silhouette=silhouette_score(X, km.labels_),
                 davies_bouldin=davies_bouldin_score(X, km.labels_))
        results.append(m)
        if mlflow:
            with mlflow.start_run(run_name=f"kmeans_k{k}"):
                mlflow.log_param("k", k)
                mlflow.log_metrics({x: v for x, v in m.items() if x != "k"})
    res = pd.DataFrame(results)
    (ROOT / "outputs").mkdir(exist_ok=True)
    res.to_csv(ROOT / "outputs" / "k_selection.csv", index=False)
    print(res.round(3).to_string(index=False))

    k_final = k_final or int(res.loc[res["silhouette"].idxmax(), "k"])  # team may override
    km = KMeans(n_clusters=k_final, n_init=10, random_state=42).fit(X)
    df["segment"] = km.labels_
    (ROOT / "models").mkdir(exist_ok=True)
    joblib.dump({"scaler": scaler, "kmeans": km, "features": FEATURES}, ROOT / "models" / "kmeans_segments.joblib")
    df.to_csv(ROOT / "data" / "processed" / "customer_segments.csv", index=False)
    print(f"Final K={k_final}. Segments saved.")


if __name__ == "__main__":
    main()
