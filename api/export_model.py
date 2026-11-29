"""
Exports the trained K-Means pipeline to models/segment_model.json so the API can
predict with numpy only (no scikit-learn or pickle needed on the server).

Run from the project root, after notebooks/03_clustering.ipynb:
    python api/export_model.py

Needs scikit-learn and pandas (development machine only).
"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
cfg = json.loads((ROOT / "models" / "selected_features.json").read_text())
pipe = joblib.load(ROOT / "models" / "kmeans_pipeline.pkl")
features = cfg["features"]
log_cols = cfg["log_columns"]

# scaler parameters per feature, in the order of `features`
prep = pipe.named_steps["prep"]
params = {}
for name, trans, cols in prep.transformers_:
    if not len(cols):
        continue
    scaler = trans.named_steps["scale"] if name == "log_scale" else trans
    for c, m, s in zip(cols, scaler.mean_, scaler.scale_):
        params[c] = (float(m), float(s))
out_order = list(log_cols) + [c for c in features if c not in log_cols]
raw_centers = pipe.named_steps["kmeans"].cluster_centers_[:, [out_order.index(c) for c in features]]

# cluster numbers in the results files are re-ordered (0 = highest median spend).
# Recover the mapping from the saved results and check it is one-to-one.
feat = pd.read_csv(ROOT / "data" / "features" / "features_clustering.csv")
final = pd.read_csv(ROOT / "data" / "results" / "customer_clusters.csv")
raw = pd.Series(pipe.predict(feat[features]), index=feat["household_key"])
pair = pd.DataFrame({"raw": raw, "final": final.set_index("household_key")["cluster"]})
assert (pair.groupby("raw")["final"].nunique() == 1).all(), "raw to final mapping is not one-to-one"
raw_to_final = pair.groupby("raw")["final"].first().to_dict()
order = sorted(raw_to_final, key=lambda r: raw_to_final[r])      # raw index for final cluster 0, 1, 2 ...
centers = raw_centers[order]

# one real customer per segment (closest to the centroid), used as demo examples
mean = np.array([params[c][0] for c in features]); scale = np.array([params[c][1] for c in features])
Xf = feat[features].to_numpy(dtype=float).copy()
use_log = np.array([c in log_cols for c in features])
Xf[:, use_log] = np.log1p(Xf[:, use_log])
Zf = (Xf - mean) / scale
final_labels = feat[["household_key"]].merge(final, on="household_key")["cluster"].to_numpy()
examples = {}
for k in range(len(centers)):
    idx = np.where(final_labels == k)[0]
    best = idx[np.linalg.norm(Zf[idx] - centers[k], axis=1).argmin()]
    examples[k] = {f: float(feat.loc[best, f]) for f in features}

model = {
    "features": features,
    "use_log": [c in log_cols for c in features],
    "mean": [params[c][0] for c in features],
    "scale": [params[c][1] for c in features],
    "centers": centers.round(10).tolist(),
    "segment_names": {int(k): v for k, v in cfg["segment_names"].items()},
    "examples": examples,
}
(ROOT / "models" / "segment_model.json").write_text(json.dumps(model, indent=2))
print("saved models/segment_model.json:", len(centers), "clusters,", len(features), "features")
