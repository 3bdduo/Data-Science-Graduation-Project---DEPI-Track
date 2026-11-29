"""Matplotlib charts for the dashboard. No Streamlit code here."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import re

import numpy as np
from matplotlib.lines import Line2D

from streamlit_app.data import DEMOGRAPHICS, DEPT_COLUMNS, NUMERIC_FEATURES

COLORS = ["#66c2a5", "#fc8d62", "#8da0cb", "#e78ac3"]


def _label(k, names):
    return f"{k}: {names[k]}"


def _clean(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def share_chart(res, selected, names):
    ks = sorted(names)
    cust = [(res.cluster == k).mean() * 100 for k in ks]
    spend = [res.loc[res.cluster == k, "total_spend"].sum() / res["total_spend"].sum() * 100 for k in ks]
    fig, ax = plt.subplots(figsize=(7, 3.6))
    x = np.arange(len(ks))
    for i, k in enumerate(ks):
        a = 1.0 if k in selected else 0.25
        ax.bar(i - 0.2, cust[i], 0.38, color=COLORS[k], alpha=a * 0.55)
        ax.bar(i + 0.2, spend[i], 0.38, color=COLORS[k], alpha=a)
        ax.text(i - 0.2, cust[i] + 1, f"{cust[i]:.0f}%", ha="center", fontsize=8)
        ax.text(i + 0.2, spend[i] + 1, f"{spend[i]:.0f}%", ha="center", fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels([names[k] for k in ks], fontsize=8)
    ax.set_ylabel("% of total")
    ax.set_title("Light bar: % of customers. Solid bar: % of spend", fontsize=9)
    _clean(ax)
    fig.tight_layout()
    return fig


def dept_chart(res, selected, names):
    ks = [k for k in sorted(names) if k in selected]
    cols = list(DEPT_COLUMNS)
    palette = ["#4e79a7", "#59a14f", "#e15759", "#f28e2b", "#b07aa1", "#9aa0a6"]
    fig, ax = plt.subplots(figsize=(7, 0.9 * len(ks) + 1.4))
    for row, k in enumerate(ks):
        left = 0
        for c, col in zip(cols, palette):
            v = res.loc[res.cluster == k, c].mean()
            ax.barh(row, v, left=left, color=col, label=DEPT_COLUMNS[c] if row == 0 else None)
            if v > 4:
                ax.text(left + v / 2, row, f"{v:.0f}", ha="center", va="center", color="white", fontsize=8)
            left += v
    ax.set_yticks(range(len(ks)))
    ax.set_yticklabels([_label(k, names) for k in ks], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("% of spend")
    ax.legend(ncol=6, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.25), frameon=False)
    _clean(ax)
    fig.tight_layout()
    return fig


def scatter_chart(res, selected, names, point=None):
    fig, ax = plt.subplots(figsize=(7, 4.6))
    for k in sorted(names):
        if k not in selected:
            continue
        d = res[res.cluster == k]
        ax.scatter(d.total_transactions, d.total_spend, s=7, alpha=0.45, color=COLORS[k], label=_label(k, names))
    if point is not None:
        ax.scatter([point["total_transactions"]], [point["total_spend"]], s=170, marker="*",
                   color="black", zorder=5, label="New customer")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Visits (log scale)")
    ax.set_ylabel("Total spend (log scale)")
    handles = [Line2D([], [], marker="o", linestyle="", color=COLORS[k], markersize=6, label=_label(k, names))
               for k in sorted(names) if k in selected]
    if point is not None:
        handles.append(Line2D([], [], marker="*", linestyle="", color="black", markersize=11, label="New customer"))
    ax.legend(handles=handles, fontsize=7)
    _clean(ax)
    fig.tight_layout()
    return fig


def distribution_chart(res, selected, names, feature, log=False):
    ks = [k for k in sorted(names) if k in selected]
    data = [res.loc[res.cluster == k, feature].dropna().values for k in ks]
    fig, ax = plt.subplots(figsize=(7, 3.8))
    bp = ax.boxplot(data, patch_artist=True, showfliers=False, tick_labels=[names[k] for k in ks]) \
        if _has_tick_labels() else ax.boxplot(data, patch_artist=True, showfliers=False, labels=[names[k] for k in ks])
    for patch, k in zip(bp["boxes"], ks):
        patch.set_facecolor(COLORS[k])
        patch.set_alpha(0.8)
    for med in bp["medians"]:
        med.set_color("black")
    if log:
        ax.set_yscale("symlog")
    ax.set_ylabel(NUMERIC_FEATURES.get(feature, feature))
    ax.tick_params(axis="x", labelsize=8)
    ax.set_title(f"{NUMERIC_FEATURES.get(feature, feature)} by segment (outliers hidden)", fontsize=9)
    _clean(ax)
    fig.tight_layout()
    return fig


def _has_tick_labels():
    from matplotlib import __version__ as v
    major, minor = (int(x) for x in v.split(".")[:2])
    return (major, minor) >= (3, 9)


def _category_order(value):
    """Order labels like 'Under 15K', '15-24K', '25-34K', '65+', '3+', 'Unknown'."""
    text = str(value)
    if text.lower().startswith("under"):
        return (-1, text)
    m = re.search(r"\d+", text)
    return (int(m.group()) if m else 999, text)


def demographics_chart(res, selected, names, attr):
    d = res[res.cluster.isin(selected) & res[attr].notna()]
    if d.empty:
        return None
    ks = [k for k in sorted(names) if k in set(d.cluster)]
    cats = sorted(d[attr].unique(), key=_category_order)
    fig, ax = plt.subplots(figsize=(7, 3.8))
    width = 0.8 / len(ks)
    for i, k in enumerate(ks):
        sub = d[d.cluster == k]
        pct = [(sub[attr] == c).mean() * 100 for c in cats]
        ax.bar(np.arange(len(cats)) + i * width, pct, width, color=COLORS[k], label=f"{_label(k, names)} (n={len(sub)})")
    ax.set_xticks(np.arange(len(cats)) + width * (len(ks) - 1) / 2)
    ax.set_xticklabels(cats, rotation=25, ha="right", fontsize=8)
    ax.set_ylabel("% of customers in the segment")
    ax.legend(fontsize=7)
    ax.set_title(f"{DEMOGRAPHICS.get(attr, attr)} (customers with demographics only)", fontsize=9)
    _clean(ax)
    fig.tight_layout()
    return fig
