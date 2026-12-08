"""Export the 3 README charts from results/ to docs/charts/.

    python tools/export_charts.py

Refuses fixture data, so a fake chart can't end up in the README.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RES, OUT = ROOT / "results", ROOT / "docs" / "charts"
INK, ACCENT, MUTED = "#1f2937", "#2563eb", "#9ca3af"


def style(ax, title: str, xlabel: str, ylabel: str) -> None:
    ax.set_title(title, loc="left", fontsize=12, color=INK, pad=10)
    ax.set_xlabel(xlabel, color=INK)
    ax.set_ylabel(ylabel, color=INK)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", color="#e5e7eb", linewidth=0.8)
    ax.set_axisbelow(True)


def pct_axis(ax) -> None:
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))


def main() -> None:
    m = json.loads((RES / "metrics.json").read_text(encoding="utf-8"))
    if m["_meta"]["is_fixture"]:
        raise SystemExit("Refusing: results/ holds synthetic fixture data.")
    OUT.mkdir(parents=True, exist_ok=True)
    src = f"Source: {m['_meta']['source']}"

    cp = pd.read_csv(RES / "07_cart_position.csv")
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(cp.cart_position, cp.reorder_rate, color=ACCENT, marker="o", markersize=3)
    ax.set_ylim(0, 1)  # zero baseline: don't exaggerate the slope
    style(ax, "Reorder rate by add-to-cart position", "Add-to-cart position (25 = 25+)", "Reorder rate")
    pct_axis(ax)
    fig.text(0.01, 0.01, src, fontsize=7, color=MUTED)
    fig.tight_layout()
    fig.savefig(OUT / "cart_position.png", dpi=150)

    lp = pd.read_csv(RES / "06b_lapse_by_order_number.csv")
    fig, ax = plt.subplots(figsize=(8, 4))
    labels = [f"{int(n)}+" if n == lp.order_number_bucket.max() else str(int(n)) for n in lp.order_number_bucket]
    ax.bar(labels, lp.lapse_rate_30d_plus, color=ACCENT)
    style(ax, "Share of orders placed after a 30+ day gap", "Order number", "Lapse rate")
    pct_axis(ax)
    fig.text(0.01, 0.01, src, fontsize=7, color=MUTED)
    fig.tight_layout()
    fig.savefig(OUT / "lapse_by_order.png", dpi=150)

    sp = RES / "survey_summary.json"
    if sp.exists():
        s = json.loads(sp.read_text(encoding="utf-8"))
        if s["_meta"]["is_fixture"]:
            raise SystemExit("Refusing: survey_summary.json is synthetic fixture data.")
        r = pd.DataFrame(s["abandon"]["top_reasons_all"]).iloc[::-1]
        n_ab = s["abandon"]["n_abandoned_last_30d"]
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.barh(r.reason, r["share"], color=ACCENT)
        style(ax, "", f"Share of abandoners (n = {n_ab} of {s['n_responses']} respondents)", "")
        fig.suptitle("Why people abandoned a cart", x=0.01, ha="left", fontsize=12, color=INK)
        ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
        ax.grid(axis="x", color="#e5e7eb", linewidth=0.8)
        ax.grid(axis="y", visible=False)
        fig.text(0.01, 0.01, "Source: own survey (convenience sample; multi-select)", fontsize=7, color=MUTED)
        fig.tight_layout()
        fig.savefig(OUT / "abandon_reasons.png", dpi=150)
    else:
        print("No survey summary yet: skipped abandon_reasons.png")
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
