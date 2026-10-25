"""Plotly Dash starter - reads data/processed/customer_segments.csv"""
from pathlib import Path
import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, dcc, html

df = pd.read_csv(Path(__file__).resolve().parents[1] / "data" / "processed" / "customer_segments.csv")
app = Dash(__name__)
server = app.server  # for deployment

app.layout = html.Div([
    html.H1("Customer Segmentation Dashboard"),
    dcc.Dropdown(sorted(df["segment"].unique()), multi=True, id="seg", placeholder="Filter segments"),
    html.Div(id="kpis"),
    dcc.Graph(id="size"), dcc.Graph(id="scatter"),
])


@app.callback(Output("kpis", "children"), Output("size", "figure"), Output("scatter", "figure"),
              Input("seg", "value"))
def update(segs):
    d = df if not segs else df[df["segment"].isin(segs)]
    kpis = f"Customers: {len(d):,} | Avg spend: {d['monetary'].mean():,.0f} | Avg frequency: {d['frequency'].mean():.1f}"
    size = px.bar(d["segment"].value_counts().sort_index().reset_index(), x="segment", y="count", title="Segment size")
    sc = px.scatter(d, x="frequency", y="monetary", color=d["segment"].astype(str), log_x=True, log_y=True,
                    title="Frequency vs Monetary")
    return kpis, size, sc


if __name__ == "__main__":
    app.run(debug=True)
