# Dashboard (Streamlit)

    streamlit run streamlit_app/app.py        # from the project root

## Tabs
| Tab | Content |
|---|---|
| Overview | KPIs for the selected segments, customers and spend by segment, segment descriptions and profile table |
| Explore | Distribution of any feature by segment, visits against spend, department mix, demographics |
| Customers | Search by household key, sort, download the selected customers as CSV |
| Try the model | Predict the segment of a customer (inputs or real examples), position on the visits and spend chart, batch prediction from a CSV, optional call to the deployed API |
| Recommendations | `reports/business_recommendations.md` and the supporting charts |

The segment filter in the sidebar applies to every tab except "Try the model".

## Files
| File | Purpose |
|---|---|
| `app.py` | The Streamlit app |
| `charts.py` | Matplotlib charts (no Streamlit code) |
| `data.py` | Loading of the result files (no Streamlit code) |
| `requirements.txt` | Dependencies for deployment |
| `tests/` | `pytest streamlit_app/tests` (needs `pip install pytest streamlit`) |

## Data used
`data/results/customer_segments_results.csv`, `reports/segment_profiles.csv`, `reports/business_recommendations.md`, `reports/figures/insights_*.png` and `models/segment_model.json`. After a new clustering run, regenerate them with the notebooks and `python api/export_model.py`.

## API mode
Set `API_URL` (environment variable or Streamlit secret) to the address of the deployed API. The "Try the model" tab then lets you choose between the local model and the API. Deployment steps are in `docs/deployment/README.md`.
