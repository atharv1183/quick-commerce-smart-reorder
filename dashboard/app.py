"""Streamlit dashboard + clickable Smart Reorder prototype.

    streamlit run dashboard/app.py
Reads only files in results/ (run the analysis, survey and PRD scripts first).
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

RES = Path(__file__).resolve().parents[1] / "results"
st.set_page_config(page_title="Repeat-Order Analysis", page_icon="🛒", layout="wide")


def j(name: str) -> dict:
    p = RES / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def c(name: str) -> pd.DataFrame | None:
    p = RES / f"{name}.csv"
    return pd.read_csv(p) if p.exists() else None


m, s, prd = j("metrics.json"), j("survey_summary.json"), j("prd_numbers.json")
if not m:
    st.error("No results/metrics.json. Run `python analysis/run_analysis.py --data-dir <folder>` first.")
    st.stop()

if m["_meta"]["is_fixture"] or s.get("_meta", {}).get("is_fixture"):
    st.warning("⚠️ Showing SYNTHETIC fixture data: numbers are fake. Re-run the pipeline on the real dataset/survey.")

st.title("Quick-commerce repeat orders & cart abandonment")
st.caption(f"Source: {m['_meta']['source']} · generated {m['_meta']['generated_at']}")

tabs = st.tabs(["Overview", "Frequency & drop-off", "Baskets & items", "Survey", "Prototype: Smart Reorder", "PRD numbers"])

with tabs[0]:
    d, r, b, bt = m["dataset"], m["repeat"], m["basket"], m["backtest"]
    a, b2, c3, d4 = st.columns(4)
    a.metric("Orders analysed", f"{d['orders']:,}")
    b2.metric("Users", f"{d['users']:,}")
    c3.metric("Order lines", f"{d['order_lines']:,}")
    d4.metric("Survey responses", s.get("n_responses", "-"))
    a, b2, c3, d4 = st.columns(4)
    a.metric("Item reorder rate (repeat orders)", f"{r['line_reorder_rate']:.0%}")
    b2.metric("Repeat orders mostly reorders", f"{r['share_orders_majority_reorder']:.0%}")
    c3.metric("Median basket (items)", f"{b['median_items_per_order']:.0f}")
    d4.metric("Median days between orders", f"{m['frequency']['median_days_between_orders']:.0f}")
    st.subheader("Smart Reorder back-test")
    st.write(f"Rule: suggest items bought in ≥{bt['threshold']:.0%} of a user's past orders. "
             f"Evaluated on {bt['users_evaluated']:,} users' next orders.")
    a, b2, c3 = st.columns(3)
    a.metric("Precision", f"{bt['precision']:.0%}")
    b2.metric("Recall (share of next basket covered)", f"{bt['recall']:.0%}")
    c3.metric("Users with a suggestion", f"{bt['share_users_with_suggestion']:.0%}")

with tabs[1]:
    st.caption("Instacart has no calendar dates, so DAU can't be computed. Orders by day/hour is the activity proxy.")
    dh = c("02b_orders_by_dow_hour")
    if dh is not None:
        st.subheader("Orders by hour, one line per day-of-week (0-6)")
        st.line_chart(dh.pivot(index="order_hour_of_day", columns="order_dow", values="orders"))
    gap = c("02c_gap_distribution")
    if gap is not None:
        st.subheader("Days between orders (30 = 30+)")
        st.bar_chart(gap.set_index("gap_days"))
    ret = c("06_dropoff_retention")
    if ret is not None:
        st.subheader("Drop-off: share of users reaching N orders")
        st.bar_chart(ret.set_index("milestone")["share_reaching"])
    lapse = c("06b_lapse_by_order_number")
    if lapse is not None:
        st.subheader("Drop-off: 30+ day lapse rate by order number (20 = 20+)")
        st.line_chart(lapse.set_index("order_number_bucket")["lapse_rate_30d_plus"])

with tabs[2]:
    bd = c("04b_basket_distribution")
    if bd is not None:
        st.subheader("Basket size (30 = 30+)")
        st.bar_chart(bd.set_index("items_bucket"))
    cp = c("07_cart_position")
    if cp is not None:
        st.subheader("Reorder rate by add-to-cart position")
        st.line_chart(cp.set_index("cart_position")["reorder_rate"])
    l, rgt = st.columns(2)
    top = c("05_top_reorder_items")
    if top is not None:
        l.subheader("Top reordered products")
        l.dataframe(top, hide_index=True, width="stretch")
    dep = c("05b_department_reorder")
    if dep is not None:
        rgt.subheader("Reorder rate by department")
        rgt.bar_chart(dep.set_index("department")["reorder_rate"])

with tabs[3]:
    if not s:
        st.info("No survey yet. Run `python survey/analyze_survey.py <export.csv>`.")
    else:
        ab = s["abandon"]
        a, b2, c3, d4 = st.columns(4)
        a.metric("Responses", s["n_responses"])
        b2.metric("Left a cart (30 days)", f"{ab['abandon_rate']:.0%}")
        c3.metric("Switched / multi-app", f"{s['switching']['switched_or_multi_app_rate']:.0%}")
        d4.metric("Would use Smart Reorder (4-5 of 5)", f"{s['smart_reorder_interest']['top2box_rate']:.0%}")
        st.subheader("Why people abandon carts (share of abandoners)")
        st.bar_chart(pd.DataFrame(ab["top_reasons_all"]).set_index("reason")["share"], horizontal=True)
        st.subheader("Why people switch apps")
        st.bar_chart(pd.DataFrame(s["switching"]["top_switch_reasons"]).set_index("reason")["share"], horizontal=True)
        ot = c("survey_open_text")
        if ot is not None:
            st.subheader("Open-text answers")
            st.dataframe(ot, hide_index=True, width="stretch")

with tabs[4]:
    st.caption("Clickable mock of the PRD's v1. Baskets are real 'usual' items for sample users in the dataset.")
    ub = c("09_usual_basket_sample")
    if ub is None or ub.empty:
        st.info("No usual-basket sample found.")
    else:
        users = ub.user_id.unique().tolist()
        uid = st.selectbox("Pretend to be user", users, format_func=lambda u: f"User {u}")
        basket = ub[ub.user_id == uid].reset_index(drop=True)
        phone = st.container(border=True)
        with phone:
            st.markdown(f"#### 🛒 Your usual · {len(basket)} items")
            st.caption(f"Based on {int(basket.past_orders.iloc[0])} past orders · ETA shown at checkout")
            keep = []
            for i, row in basket.iterrows():
                cols = st.columns([6, 2, 2])
                on = cols[0].checkbox(row.product_name, value=True, key=f"{uid}-{i}")
                cols[1].caption(row.department)
                qty = cols[2].number_input("Qty", 1, 10, 1, key=f"q{uid}-{i}", label_visibility="collapsed")
                cols[0].caption(f"in {row.buy_frequency:.0%} of your orders")
                if on:
                    keep.append((row.product_name, qty))
            if st.button(f"Add {len(keep)} items to cart", type="primary", width="stretch", disabled=not keep):
                st.session_state["cart"] = keep
        if st.session_state.get("cart"):
            st.success("Cart ready: " + ", ".join(f"{q}× {n}" for n, q in st.session_state["cart"]))
            st.caption("Prototype stops here. Checkout is out of scope.")

with tabs[5]:
    if not prd:
        st.info("Run `python prd/build_prd.py --allow-missing` to compute RICE and the A/B sample size.")
    else:
        st.subheader("RICE")
        st.markdown(prd["rice_table_md"])
        ab = prd["ab"]
        if ab.get("n_per_arm"):
            st.subheader("A/B sample size")
            st.write(f"Baseline {ab['baseline']:.1%} · MDE {ab['mde_relative']:.0%} relative · "
                     f"α {ab['alpha']} · power {ab['power']:.0%} → **{ab['n_per_arm']:,} users per arm**")
        st.subheader("Projection")
        st.markdown(prd["projection_md"])
