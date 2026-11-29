# Model card: customer segmentation

| | |
|---|---|
| Task | Assign a customer to one of 4 behavioral segments |
| Algorithm | K-Means, K = 4 (`random_state` 42, `n_init` 20) |
| Input features | `recency` (days since last purchase), `total_transactions` (visits), `total_spend` |
| Preprocessing | `log1p` on every feature, then StandardScaler |
| Training data | 2,500 customers of the Dunnhumby "The Complete Journey" data, 711 days, fuel / coupons / store supplies excluded |
| Selection | Silhouette 0.32, smallest segment 410 customers, subsample ARI 0.91 (see `docs/kmeans/README.md`) |

## Files
| File | Use |
|---|---|
| `kmeans_pipeline.pkl` | scikit-learn pipeline (log, scaler, KMeans). Cluster numbers are the raw KMeans labels |
| `selected_features.json` | Features, K and segment names |
| `segment_model.json` | The same model as plain numbers (scaler mean and scale, centers, example customers). Cluster numbers follow the results files (0 = highest median spend). Used by the API and the dashboard, numpy only |

Create `segment_model.json` again after a new clustering run: `python api/export_model.py`.

## Segments
| Cluster | Name |
|---|---|
| 0 | Loyal High-Value |
| 1 | Mid-Value, Cooling |
| 2 | Recent Low-Mid Value |
| 3 | Lapsing Low-Value |

## Limits
- Segments are defined by activity level only. Coupons, departments and demographics do not drive them.
- Silhouette is 0.32 and neighboring segments overlap. `border_distance` in the API response shows how close a customer is to the border with the second closest segment.
- Inputs must be measured like the training data: recency and visits over the same kind of period (about two years) and total spend in the same currency units. Customers with other observation windows are not comparable.
- The model does not update itself. Retrain when behavior changes.
