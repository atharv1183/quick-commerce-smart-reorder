"""Write 3 CV bullets using ONLY numbers found in results/*.json.

    python cv/make_bullets.py

Refuses fixture data. Drops a claim (and says why) when its number is missing,
the survey has fewer than 30 responses, or the projection assumptions aren't set.
Writes cv/cv_bullets.md with a provenance table: every number -> file + key.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"


def load(name: str) -> dict:
    p = RES / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def main() -> None:
    import sys
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows console
    ap = argparse.ArgumentParser()
    ap.add_argument("--allow-fixture", action="store_true", help="testing only: output is stamped FAKE")
    args = ap.parse_args()

    m, s, p = load("metrics.json"), load("survey_summary.json"), load("prd_numbers.json")
    if not m:
        raise SystemExit("results/metrics.json missing. Run the analysis first.")
    fixture = m["_meta"]["is_fixture"] or s.get("_meta", {}).get("is_fixture", False)
    if fixture and not args.allow_fixture:
        raise SystemExit("Refusing: results come from SYNTHETIC fixture data. Run on the real dataset and survey.")

    prov: list[tuple[str, str, str]] = []
    notes: list[str] = []

    def num(label, value, file, key):
        prov.append((label, value, f"{file} → {key}"))
        return value

    d, r, bt, dr = m["dataset"], m["repeat"], m["backtest"], m["dropoff"]

    # Pre-format every number (keeps f-strings simple and portable).
    orders, lines, users = f"{d['orders']:,}", f"{d['order_lines'] / 1e6:.1f}M", f"{d['users']:,}"
    reorder = f"{r['line_reorder_rate']:.0%}"
    bt_users, prec, rec = f"{bt['users_evaluated']:,}", f"{bt['precision']:.0%}", f"{bt['recall']:.0%}"

    # Bullet 1: data analysis
    b1 = (f"Analysed {num('orders', orders, 'metrics.json', 'dataset.orders')} grocery orders "
          f"({num('order lines', lines, 'metrics.json', 'dataset.order_lines')} line items, "
          f"{num('users', users, 'metrics.json', 'dataset.users')} users) in SQL (DuckDB) to size repeat behaviour: "
          f"{num('item reorder rate', reorder, 'metrics.json', 'repeat.line_reorder_rate')} of items in repeat orders were reorders")
    l2, l20 = dr.get("lapse_rate_order_2"), dr.get("lapse_rate_order_20_plus")
    if l2 and l20:
        ratio = f"{l2 / l20:.1f}x"
        if l2 / l20 >= 1.2:
            num("lapse ratio", ratio, "metrics.json", "dropoff.lapse_rate_order_2 / dropoff.lapse_rate_order_20_plus")
            b1 += f", and 30-day lapse risk was {ratio} higher at the 2nd order than the 20th+"
        else:
            notes.append(f"Lapse claim dropped: 2nd-order lapse rate is only {ratio} the 20th+ rate, not a finding.")
    b1 += "."

    # Bullet 2: user research + teardown
    n = s.get("n_responses", 0)
    if n >= 30:
        ab = s["abandon"]
        rate = f"{ab['abandon_rate']:.0%}"
        top = ab["top_reasons_all"][0] if ab["top_reasons_all"] else None
        b2 = (f"Surveyed {num('survey responses', str(n), 'survey_summary.json', 'n_responses')} quick-commerce users and tore down "
              f"the onboarding-to-reorder flows of 2 apps, finding 3 product gaps; "
              f"{num('abandon rate', rate, 'survey_summary.json', 'abandon.abandon_rate')} had abandoned a cart in 30 days")
        if top:
            share = f"{top['share']:.0%}"
            b2 += (f", most often due to \"{top['reason'][0].lower() + top['reason'][1:]}\" "
                   f"({num('top reason share', share, 'survey_summary.json', 'abandon.top_reasons_all.0.share')} of abandoners)")
        b2 += "."
    else:
        b2 = "Tore down the onboarding-to-reorder flows of 2 quick-commerce apps and identified 3 product gaps."
        notes.append(f"Survey claim dropped: {n} responses (need 30+).")

    # Bullet 3: PRD
    b3 = (f"Wrote a PRD for a one-tap \"Smart Reorder\" cart, back-tested on "
          f"{num('back-test users', bt_users, 'metrics.json', 'backtest.users_evaluated')} users "
          f"({num('precision', prec, 'metrics.json', 'backtest.precision')} precision, "
          f"{num('recall', rec, 'metrics.json', 'backtest.recall')} of next basket covered)")
    rice = [x for x in p.get("rice", []) if x.get("rank")]
    me = next((x for x in rice if x["name"].startswith("Smart Reorder")), None)
    if me and p.get("rice_reviewed"):
        b3 += f"; ranked #{me['rank']} of {len(rice)} options via RICE"
    elif me:
        notes.append("RICE rank dropped: set reviewed_by_me=true in prd/rice_inputs.json after checking impact/confidence/effort.")
    if p.get("ab", {}).get("n_per_arm"):
        npa = f"{p['ab']['n_per_arm']:,}"
        b3 += f", designed an A/B test ({num('A/B n per arm', npa, 'prd_numbers.json', 'ab.n_per_arm')} users/arm)"
    proj = p.get("projection", {}).get("projected_order_lift")
    if proj is not None:
        pj = f"{proj:.1%}"
        b3 += (f", projected +{num('projected lift', pj, 'prd_numbers.json', 'projection.projected_order_lift')} "
               f"orders under stated adoption assumptions")
    else:
        notes.append("Projection dropped: set adoption_assumption and frequency_lift_assumption in prd/rice_inputs.json.")
    b3 += " and built a Streamlit dashboard with a clickable prototype."

    stamp = "**FAKE: built from fixture data. Do not use.**\n\n" if fixture else ""
    md = f"# CV bullets\n\n{stamp}" + "\n".join(f"- {b}" for b in (b1, b2, b3))
    md += "\n\n## Where every number comes from\n\n| Number | Value | Source |\n|---|---|---|\n"
    md += "\n".join(f"| {a} | {v} | `results/{src}` |" for a, v, src in prov)
    if notes:
        md += "\n\n## Dropped claims\n\n" + "\n".join(f"- {x}" for x in notes)
    md += ("\n\n## Before you paste\n\n- Keep each bullet to 1–2 lines; cut clauses rather than rounding numbers up.\n"
           "- Be ready to explain every number in an interview (method, caveat, what you'd do next).\n"
           "- \"Projected\" numbers must stay labelled as projections.\n")
    out = ROOT / "cv" / "cv_bullets.md"
    out.write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
