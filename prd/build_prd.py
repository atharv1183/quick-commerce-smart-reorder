"""Compute RICE, A/B sample size and impact projection, then render the PRD.

    python prd/build_prd.py                 # fails if any number is missing
    python prd/build_prd.py --allow-missing # draft mode: leaves MISSING markers

Reads:  results/metrics.json, results/survey_summary.json, prd/rice_inputs.json
Writes: results/prd_numbers.json, prd/PRD_smart_reorder.md
Placeholders in the template look like {{source:dotted.path|format}}
  source = metrics | survey | prd      format = pct | pct1 | int | num1 | num2 | raw
"""
from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"


def load_json(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def get(d, path: str):
    cur = d
    for part in path.split("."):
        if isinstance(cur, list):
            cur = cur[int(part)] if part.isdigit() and int(part) < len(cur) else None
        elif isinstance(cur, dict):
            cur = cur.get(part)
        else:
            return None
        if cur is None:
            return None
    return cur


def two_prop_n(p1: float, mde_rel: float, alpha: float, power: float) -> int:
    p2 = p1 * (1 + mde_rel)
    z_a = NormalDist().inv_cdf(1 - alpha / 2)
    z_b = NormalDist().inv_cdf(power)
    pbar = (p1 + p2) / 2
    num = (z_a * math.sqrt(2 * pbar * (1 - pbar)) + z_b * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return math.ceil(num / (p2 - p1) ** 2)


def fmt(v, f: str) -> str:
    if f == "pct":
        return f"{v * 100:.0f}%"
    if f == "pct1":
        return f"{v * 100:.1f}%"
    if f == "int":
        return f"{int(round(v)):,}"
    if f == "num1":
        return f"{v:.1f}"
    if f == "num2":
        return f"{v:.2f}"
    return str(v)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--allow-missing", action="store_true")
    args = ap.parse_args()

    src = {
        "metrics": load_json(RES / "metrics.json"),
        "survey": load_json(RES / "survey_summary.json"),
    }
    inputs = load_json(ROOT / "prd" / "rice_inputs.json")

    def resolve(ref: str):
        s, path = ref.split(":", 1)
        return get(src.get(s, {}), path)

    # ---- RICE ----
    rice = []
    for f in inputs["features"]:
        parts = [resolve(r) for r in f["reach_from"]]
        reach = math.prod(parts) if all(p is not None for p in parts) else None
        score = (reach * 100 * f["impact"] * f["confidence"] / f["effort_person_months"]) if reach is not None else None
        rice.append({**f, "reach": reach, "score": score})
    ranked = sorted([r for r in rice if r["score"] is not None], key=lambda r: -r["score"])
    for i, r in enumerate(ranked, 1):
        r["rank"] = i

    # ---- A/B sample size ----
    ab = dict(inputs["ab_test"])
    base = resolve(ab["baseline_from"])
    ab["baseline"] = base
    ab["n_per_arm"] = two_prop_n(base, ab["mde_relative"], ab["alpha"], ab["power"]) if base else None
    ab["n_total"] = ab["n_per_arm"] * 2 if ab["n_per_arm"] else None

    # ---- Impact projection (only if the user set both assumptions) ----
    im = inputs["impact_model"]
    addressable = resolve("metrics:repeat.share_orders_majority_reorder")
    proj = None
    if im["adoption_assumption"] is not None and im["frequency_lift_assumption"] is not None and addressable is not None:
        proj = addressable * im["adoption_assumption"] * im["frequency_lift_assumption"]

    # ---- Pre-formatted blocks ----
    reasons = get(src["survey"], "abandon.top_reasons_all") or []
    switch = get(src["survey"], "switching.top_switch_reasons") or []
    rice_md = "| Rank | Feature | Reach (% users/qtr) | Impact | Confidence | Effort (p-m) | RICE |\n|---|---|---|---|---|---|---|\n"
    for r in sorted(rice, key=lambda r: r.get("rank", 99)):
        rice_md += (f"| {r.get('rank', '-')} | {r['name']} | {fmt(r['reach'], 'pct') if r['reach'] is not None else 'MISSING'} "
                    f"| {r['impact']} | {r['confidence']:.0%} | {r['effort_person_months']} "
                    f"| {fmt(r['score'], 'num1') if r['score'] is not None else 'MISSING'} |\n")
    rice_md += "\n" + "\n".join(f"- **{r['name']}**: reach = {r['reach_note']} Impact: {r['impact_note']} "
                                 f"Confidence: {r['confidence_note']} Effort: {r['effort_note']}" for r in rice)

    prd_numbers = {
        "rice": rice, "rice_table_md": rice_md, "rice_reviewed": inputs.get("reviewed_by_me", False),
        "rice_winner": ranked[0]["name"] if ranked else None,
        "ab": ab,
        "projection": {"addressable_share": addressable, **im, "projected_order_lift": proj},
        "survey_reasons_md": "\n".join(f"- {r['reason']}: {r['count']} of {get(src['survey'], 'abandon.n_abandoned_last_30d')} abandoners ({fmt(r['share'], 'pct')})" for r in reasons) or None,
        "switch_reasons_md": "\n".join(f"- {r['reason']}: {fmt(r['share'], 'pct')}" for r in switch) or None,
        "projection_md": (f"If {fmt(im['adoption_assumption'], 'pct')} of eligible orders adopt Smart Reorder (assumption) and adopters "
                          f"order {fmt(im['frequency_lift_assumption'], 'pct')} more often (assumption), total orders rise by about "
                          f"**{fmt(proj, 'pct1')}** ({fmt(addressable, 'pct')} eligible x adoption x lift).") if proj is not None
                         else "_Projection not computed: set adoption_assumption and frequency_lift_assumption in prd/rice_inputs.json._",
    }
    src["prd"] = prd_numbers
    (RES / "prd_numbers.json").write_text(json.dumps(prd_numbers, indent=2, default=str), encoding="utf-8")

    # ---- Render ----
    tpl = (ROOT / "prd" / "PRD_smart_reorder.template.md").read_text(encoding="utf-8")
    missing = []

    def sub(m: re.Match) -> str:
        ref, _, f = m.group(1).partition("|")
        v = resolve(ref.strip())
        if v is None:
            missing.append(ref.strip())
            return f"⟨MISSING: {ref.strip()}⟩"
        return fmt(v, f.strip() or "raw")

    out = re.sub(r"\{\{(.+?)\}\}", sub, tpl)

    fixture = get(src["metrics"], "_meta.is_fixture") or get(src["survey"], "_meta.is_fixture")
    banners = []
    if fixture:
        banners.append("> ⚠️ **BUILT FROM SYNTHETIC FIXTURE DATA. Every number below is fake. Re-run on real data.**")
    if not inputs.get("reviewed_by_me"):
        banners.append("> ⚠️ RICE impact/confidence/effort are unreviewed suggestions (set reviewed_by_me in prd/rice_inputs.json).")
    if "✍️" in out:
        banners.append("> ✍️ Sections marked ✍️ still need your own writing (teardown gaps, design notes).")
    if banners:
        out = "\n".join(banners) + "\n\n" + out

    if missing and not args.allow_missing:
        raise SystemExit("Missing numbers (run the analysis + survey first, or use --allow-missing for a draft):\n  "
                         + "\n  ".join(sorted(set(missing))))
    (ROOT / "prd" / "PRD_smart_reorder.md").write_text(out, encoding="utf-8")
    print(f"PRD -> prd/PRD_smart_reorder.md  (missing: {len(set(missing))})")
    if ranked:
        print("RICE ranking: " + "  >  ".join(f"{r['name']} ({r['score']:.1f})" for r in ranked))
    if ab["n_per_arm"]:
        print(f"A/B: baseline {ab['baseline']:.3f}, MDE {ab['mde_relative']:.0%} relative -> {ab['n_per_arm']:,} per arm")


if __name__ == "__main__":
    main()
