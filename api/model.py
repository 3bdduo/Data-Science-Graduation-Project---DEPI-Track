"""Segment prediction with numpy only. Loads models/segment_model.json."""
import json
from pathlib import Path

import numpy as np


class SegmentModel:
    def __init__(self, path):
        m = json.loads(Path(path).read_text(encoding="utf-8"))
        self.features = m["features"]
        self.use_log = np.array(m["use_log"], dtype=bool)
        self.mean = np.array(m["mean"], dtype=float)
        self.scale = np.array(m["scale"], dtype=float)
        self.centers = np.array(m["centers"], dtype=float)
        self.names = {int(k): v for k, v in m["segment_names"].items()}
        self.examples = {int(k): v for k, v in m.get("examples", {}).items()}

    def transform(self, X):
        X = np.asarray(X, dtype=float).copy()
        X[:, self.use_log] = np.log1p(X[:, self.use_log])
        return (X - self.mean) / self.scale

    def predict(self, X):
        """X: array (n, n_features) in the order of `self.features`. Returns cluster numbers."""
        Z = self.transform(X)
        d = np.linalg.norm(Z[:, None, :] - self.centers[None, :, :], axis=2)
        return d.argmin(axis=1), d

    def predict_one(self, **values):
        x = [[values[f] for f in self.features]]
        labels, d = self.predict(x)
        order = np.argsort(d[0])
        best, second = int(order[0]), int(order[1])
        # share of the distance gap between the two closest segments: 0 = on the border, 1 = far from it
        gap = float((d[0][second] - d[0][best]) / (d[0][second] + d[0][best]))
        return {"cluster": best, "segment_name": self.names[best],
                "second_closest_cluster": second, "second_closest_segment": self.names[second],
                "border_distance": round(gap, 3)}
