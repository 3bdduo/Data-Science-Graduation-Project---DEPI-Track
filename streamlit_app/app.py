"""
Customer segments dashboard (Streamlit).

Run from the project root:
    streamlit run streamlit_app/app.py

Optional: set API_URL (environment variable or Streamlit secret) to the address of the
deployed FastAPI service to test the model through the API in the "Try the model" tab.
"""
import json
import os
import sys
import urllib.request
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from api.model import SegmentModel  # noqa: E402
from streamlit_app import charts, data  # noqa: E402

st.set_page_config(page_title="Customer Segments", layout="wide")


@st.cache_data
def get_results():
    return data.load_results()


@st.cache_data
def get_profiles():
    return data.load_profiles()


@st.cache_resource
def get_model():
    return SegmentModel(ROOT / "models" / "segment_model.json")


def show(fig):
    if fig is None:
        st.info("No data for this selection.")
        return
    st.pyplot(fig)
    plt.close(fig)


def api_url():
    url = os.environ.get("API_URL")
    if not url:
        try:
            url = st.secrets["API_URL"]
        except Exception:
            url = None
    return url.rstrip("/") if url else None


def call_api(url, payload):
    req = urllib.request.Request(url + "/predict", data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)


res = get_results()
profiles = get_profiles().set_index("cluster")
model = get_model()
names = data.segment_names(res)
ids = sorted(names)

# ------------------------------------------------------------------ sidebar
st.sidebar.title("Customer Segments")
selected = st.sidebar.multiselect("Segments", options=ids, default=ids,
                                  format_func=lambda k: f"{k}: {names[k]}")
st.sidebar.caption("The filter applies to every tab except 'Try the model'. Segments come from a K-Means model "
                   "on recency, visits and spend (4 segments, silhouette 0.32).")
if not selected:
    st.warning("Select at least one segment in the sidebar.")
    st.stop()
sel = res[res.cluster.isin(selected)]

st.title("Customer Segmentation Dashboard")
tabs = st.tabs(["Overview", "Explore", "Customers", "Try the model", "Recommendations"])

# ----------------------------------------------------------------- overview
with tabs[0]:
    c = st.columns(6)
    c[0].metric("Customers", f"{len(sel):,}")
    c[1].metric("Share of customers", f"{len(sel) / len(res) * 100:.1f}%")
    c[2].metric("Share of spend", f"{sel.total_spend.sum() / res.total_spend.sum() * 100:.1f}%")
    c[3].metric("Median recency (days)", f"{sel.recency.median():.0f}")
    c[4].metric("Median visits", f"{sel.total_transactions.median():.0f}")
    c[5].metric("Median spend", f"{sel.total_spend.median():,.0f}")

    left, right = st.columns(2)
    with left:
        st.subheader("Customers and spend by segment")
        show(charts.share_chart(res, selected, names))
    with right:
        st.subheader("Segments")
        for k in selected:
            p = profiles.loc[k]
            st.markdown(f"**{k}: {names[k]}**  \n"
                        f"{p.pct_customers:.1f}% of customers, {p.pct_of_spend:.1f}% of spend. "
                        f"Median {p.median_visits:.0f} visits, recency {p.median_recency_days:.0f} days, "
                        f"spend {p.median_spend:,.0f}. Coupon users {p.pct_redeemed_coupons:.1f}%, "
                        f"spend change in the last 13 weeks {p.spend_change_last13_vs_prior13_pct:+.1f}%.")

    st.subheader("Segment profile (medians)")
    table = profiles.loc[selected, ["segment", "customers", "pct_customers", "pct_of_spend", "median_recency_days",
                                    "median_visits", "median_spend", "median_basket_value",
                                    "median_visits_per_week", "pct_redeemed_coupons", "avg_campaigns_received",
                                    "pct_never_targeted", "spend_change_last13_vs_prior13_pct",
                                    "pct_no_purchase_last_13_weeks"]].reset_index()
    st.dataframe(table, hide_index=True)

# ------------------------------------------------------------------ explore
with tabs[1]:
    a, b = st.columns(2)
    with a:
        st.subheader("Distribution by segment")
        feature = st.selectbox("Feature", list(data.NUMERIC_FEATURES), format_func=data.NUMERIC_FEATURES.get)
        log_scale = st.checkbox("Log scale", value=feature in ("total_spend", "total_transactions"))
        show(charts.distribution_chart(res, selected, names, feature, log_scale))
    with b:
        st.subheader("Visits and spend")
        show(charts.scatter_chart(res, selected, names))
    a, b = st.columns(2)
    with a:
        st.subheader("Department mix of spend")
        show(charts.dept_chart(res, selected, names))
    with b:
        st.subheader("Demographics")
        attr = st.selectbox("Attribute", list(data.DEMOGRAPHICS), format_func=data.DEMOGRAPHICS.get)
        has = sel[attr].notna()
        st.caption(f"{int(has.sum())} of {len(sel)} selected customers have demographics. "
                   "Segment 3 has none, and the differences between segments are not statistically significant.")
        show(charts.demographics_chart(res, selected, names, attr))

# ---------------------------------------------------------------- customers
with tabs[2]:
    q1, q2, q3 = st.columns([2, 2, 1])
    query = q1.text_input("Search household key")
    sort_by = q2.selectbox("Sort by", ["total_spend", "total_transactions", "recency", "avg_basket_value"],
                           format_func=lambda x: data.NUMERIC_FEATURES.get(x, x))
    rows = q3.number_input("Rows", min_value=10, max_value=500, value=50, step=10)
    cols = ["household_key", "cluster", "segment_name", "recency", "total_transactions", "total_spend",
            "avg_basket_value", "coupons_redeemed", "campaigns_received"]
    view = sel[cols]
    if query.strip():
        view = view[view.household_key.astype(str).str.startswith(query.strip())]
    view = view.sort_values(sort_by, ascending=(sort_by == "recency"))
    st.caption(f"{len(view):,} customers match. Showing the first {int(rows)}.")
    st.dataframe(view.head(int(rows)), hide_index=True)
    st.download_button("Download the selected customers (CSV)", sel.to_csv(index=False).encode("utf-8"),
                       file_name="selected_customers.csv", mime="text/csv")

# ---------------------------------------------------------- try the model
FIELDS = {"recency": "recency", "visits": "total_transactions", "spend": "total_spend"}
DEFAULTS = {"recency": 10.0, "visits": 50.0, "spend": 1500.0}
for key, value in DEFAULTS.items():
    st.session_state.setdefault(key, value)


def apply_example():
    choice = st.session_state.get("example", "Custom")
    if choice != "Custom":
        ex = model.examples[int(choice.split(":")[0])]
        st.session_state["recency"] = float(ex["recency"])
        st.session_state["visits"] = float(ex["total_transactions"])
        st.session_state["spend"] = float(ex["total_spend"])


with tabs[3]:
    st.subheader("Try the model")
    st.write("Enter a customer's recency, number of visits and total spend. The model returns the segment. "
             "Examples are real customers from the data.")
    url = api_url()
    mode = "Local model"
    if url:
        mode = st.radio("Run the prediction with", ["Local model", f"API ({url})"], horizontal=True)

    ex_options = ["Custom"] + [f"{k}: {model.names[k]}" for k in sorted(model.examples)]
    st.selectbox("Start from an example", ex_options, key="example", on_change=apply_example)
    i1, i2, i3 = st.columns(3)
    i1.number_input("Recency (days since last purchase)", min_value=0.0, max_value=3650.0, step=1.0, key="recency")
    i2.number_input("Visits (number of baskets)", min_value=1.0, max_value=100000.0, step=1.0, key="visits")
    i3.number_input("Total spend", min_value=0.0, max_value=10000000.0, step=50.0, key="spend")
    point = {"recency": st.session_state["recency"], "total_transactions": st.session_state["visits"],
             "total_spend": st.session_state["spend"]}

    result, error = None, None
    if mode == "Local model":
        result = model.predict_one(**point)
    elif st.button("Call the API"):
        try:
            result = call_api(url, point)
        except Exception as exc:
            error = str(exc)

    left, right = st.columns(2)
    with left:
        if error:
            st.error(f"API call failed: {error}")
        elif result:
            st.success(f"Segment {result['cluster']}: {result['segment_name']}")
            st.write(f"Second closest segment: {result['second_closest_segment']}. "
                     f"Border distance: {result['border_distance']:.2f} (0 means on the border between the two segments).")
            p = profiles.loc[result["cluster"]]
            st.markdown(f"This segment is {p.pct_customers:.1f}% of customers and {p.pct_of_spend:.1f}% of spend. "
                        f"Typical customer: {p.median_visits:.0f} visits, recency {p.median_recency_days:.0f} days, "
                        f"spend {p.median_spend:,.0f}. See the Recommendations tab for what to do with it.")
        else:
            st.info("Press the button to call the API.")
    with right:
        show(charts.scatter_chart(res, set(ids), names, point))

    st.subheader("Predict many customers from a CSV")
    st.caption("The file needs the columns recency, total_transactions and total_spend.")
    up = st.file_uploader("CSV file", type=["csv"])
    if up is not None:
        try:
            df = pd.read_csv(up)
            missing = [c for c in model.features if c not in df.columns]
            if missing:
                st.error(f"Missing columns: {', '.join(missing)}")
            else:
                X = df[model.features].apply(pd.to_numeric, errors="coerce")
                bad = X.isna().any(axis=1) | (X["recency"] < 0) | (X["total_transactions"] < 1) | (X["total_spend"] < 0)
                if bad.any():
                    st.warning(f"{int(bad.sum())} rows have missing or invalid values and are left out.")
                labels, _ = model.predict(X[~bad].to_numpy(dtype=float))
                out = df[~bad].copy()
                out["cluster"] = labels
                out["segment_name"] = [model.names[int(k)] for k in labels]
                st.dataframe(out.head(200), hide_index=True)
                st.download_button("Download predictions (CSV)", out.to_csv(index=False).encode("utf-8"),
                                   file_name="predicted_segments.csv", mime="text/csv")
        except Exception as exc:
            st.error(f"Could not read the file: {exc}")

# ---------------------------------------------------------- recommendations
with tabs[4]:
    st.markdown(data.load_recommendations())
    st.subheader("Supporting charts")
    for file, caption in data.FIGURES:
        path = ROOT / "reports" / "figures" / file
        if path.exists():
            st.image(str(path), caption=caption)
