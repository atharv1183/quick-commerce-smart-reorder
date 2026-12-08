"""Build docs/project_report.pdf: an honest status report of this project.

    python tools/make_report.py --repo-url https://github.com/<you>/<repo>

The report checks the project itself instead of trusting anyone's word:
- runs the full pipeline on synthetic fixture data (pass/fail + row counts only,
  never the fake values)
- includes real headline numbers ONLY if results/ holds non-fixture outputs
- marks each step Done / Pending from the files that actually exist
Re-run it after each step to get an updated report.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable


def run(*args: str) -> tuple[bool, str]:
    p = subprocess.run([PY, *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode == 0, p.stdout + p.stderr


def load(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def pipeline_test() -> list[list[str]]:
    """Run every stage on synthetic data in a temp folder. Report pass/fail only."""
    rows = []
    res = ROOT / "results"
    backup = Path(tempfile.mkdtemp()) / "results_backup"
    if res.exists():
        shutil.move(str(res), str(backup))  # never touch real outputs
    tmp = res
    try:
        ok, _ = run("tests/make_fixtures.py")
        rows.append(["Generate synthetic fixtures", "PASS" if ok else "FAIL", ""])
        ok, out = run("analysis/run_analysis.py", "--data-dir", "data/fixture", "--out-dir", str(tmp))
        n_q = sum(1 for line in out.splitlines() if " rows " in line)
        rows.append(["SQL analysis (DuckDB)", "PASS" if ok else "FAIL", f"{n_q} queries executed"])
        ok, _ = run("survey/analyze_survey.py", "survey/fixture/responses.csv", "--out-dir", str(tmp))
        rows.append(["Survey analysis", "PASS" if ok else "FAIL", ""])
        ok, out = run("tests/test_dashboard.py")
        dash_ok = ok and "exceptions: []" in out
        rows.append(["Dashboard + prototype (Streamlit AppTest)", "PASS" if dash_ok else "FAIL",
                     "all tabs render; 'Add to cart' click works" if dash_ok else ""])
        ok, out = run("cv/make_bullets.py")
        refused = (not ok) and "Refusing" in out
        rows.append(["CV generator refuses synthetic data", "PASS" if refused else "FAIL", "safety check"])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        if backup.exists():
            shutil.move(str(backup), str(res))
        shutil.rmtree(ROOT / "data" / "fixture", ignore_errors=True)
        shutil.rmtree(ROOT / "survey" / "fixture", ignore_errors=True)
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-url", default="")
    ap.add_argument("--author", default="")
    ap.add_argument("--skip-test", action="store_true")
    args = ap.parse_args()

    # The dashboard test reads results/, so test against fixtures only when no real results exist.
    m = load(ROOT / "results" / "metrics.json")
    s = load(ROOT / "results" / "survey_summary.json")
    p = load(ROOT / "results" / "prd_numbers.json")
    real_m = bool(m) and not m["_meta"]["is_fixture"]
    real_s = bool(s) and not s.get("_meta", {}).get("is_fixture") and s.get("n_responses", 0) >= 30
    teardown_done = (ROOT / "teardown" / "teardown.md").exists()
    prd_done = (ROOT / "prd" / "PRD_smart_reorder.md").exists() and real_m and real_s

    test_rows = [] if args.skip_test or real_m else pipeline_test()

    ss = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=ss["Title"], fontSize=17, spaceAfter=4)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=12, spaceBefore=10, spaceAfter=4)
    body = ParagraphStyle("b", parent=ss["BodyText"], fontSize=9.5, leading=13)
    small = ParagraphStyle("s", parent=body, fontSize=8.5, textColor=colors.HexColor("#555555"))

    def table(rows, widths, header=True):
        t = Table([[Paragraph(str(c), body) for c in r] for r in rows], colWidths=[w * mm for w in widths])
        style = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BBBBBB")),
                 ("VALIGN", (0, 0), (-1, -1), "TOP")]
        if header:
            style.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EEF2F7")))
        t.setStyle(TableStyle(style))
        return t

    done, pend = "Done", "Pending"
    status_rows = [
        ["Step", "What", "Status"],
        ["0. Tooling", "SQL pipeline, survey analyser, PRD builder, dashboard, CV generator, tests", done],
        ["1. Data analysis", "Instacart dataset run through 14 SQL queries", done if real_m else pend],
        ["2. User research", "Google Form survey, 30+ responses, coded open text", done if real_s else pend],
        ["3. Teardown", "2 quick-commerce apps, 3 tasks each, 3 evidenced gaps", done if teardown_done else pend],
        ["4. PRD", "Smart Reorder PRD with metrics, A/B plan, RICE", done if prd_done else "Template ready; numbers pending"],
        ["5. Dashboard", "Streamlit dashboard + clickable prototype", done if real_m else "Built and tested; real data pending"],
        ["6. CV bullets", "Generated only from produced numbers", done if (real_m and real_s) else pend],
    ]
    overall = "Complete" if all(r[2] == done for r in status_rows[1:]) else "In progress"

    story = [
        Paragraph("Quick-Commerce Repeat-Order &amp; Cart Abandonment Analysis + Smart Reorder PRD", h1),
        Paragraph(f"Project status report · generated {date.today():%d %B %Y}"
                  + (f" · {args.author}" if args.author else ""), small),
        Paragraph(f"Repository: <link href='{args.repo_url}' color='blue'>{args.repo_url}</link>" if args.repo_url else "", small),
        Spacer(1, 6),
        Paragraph(f"<b>Overall status: {overall}.</b> This report is generated by <font face='Courier'>tools/make_report.py</font> "
                  "from the files in the repository. It marks a step Done only when its outputs exist, and it never "
                  "shows numbers from synthetic test data.", body),
        Paragraph("Objective", h2),
        Paragraph("Use public order data, a user survey and a two-app teardown to find where quick-commerce users lose "
                  "time or drop off, then specify one feature (Smart Reorder, an editable one-tap \"usual cart\") with "
                  "success metrics, an A/B test plan and RICE prioritisation against two alternatives.", body),
        Paragraph("Progress", h2),
        table(status_rows, [32, 105, 40]),
        Paragraph("Method", h2),
    ]
    sql_rows = [["Query", "Purpose"]]
    for f in sorted((ROOT / "analysis" / "sql").glob("*.sql")):
        first = f.read_text(encoding="utf-8").splitlines()[0].lstrip("- ").strip()
        sql_rows.append([f.name, first.replace("{{min_orders}}", "N").replace("{{threshold}}", "T")])
    story += [Paragraph("Dataset: Instacart Market Basket Analysis (Kaggle). Engine: DuckDB SQL with Python/pandas. "
                        "Survey: 13-question Google Form. Prioritisation: RICE. Test design: two-proportion sample size.", body),
              Spacer(1, 4), table(sql_rows, [55, 122])]

    story.append(Paragraph("Results", h2))
    if real_m:
        d, r, b, bt = m["dataset"], m["repeat"], m["basket"], m["backtest"]
        res = [["Metric", "Value", "Source"],
               ["Orders / users / order lines", f"{d['orders']:,} / {d['users']:,} / {d['order_lines']:,}", "dataset.*"],
               ["Item reorder rate (repeat orders)", f"{r['line_reorder_rate']:.1%}", "repeat.line_reorder_rate"],
               ["Repeat orders that are mostly reorders", f"{r['share_orders_majority_reorder']:.1%}", "repeat.share_orders_majority_reorder"],
               ["Median basket size", f"{b['median_items_per_order']:.0f} items", "basket.median_items_per_order"],
               ["Usual-basket back-test precision / recall", f"{bt['precision']:.1%} / {bt['recall']:.1%} ({bt['users_evaluated']:,} users)", "backtest.*"]]
        if real_s:
            res.append(["Survey responses / abandoned a cart in 30 days", f"{s['n_responses']} / {s['abandon']['abandon_rate']:.0%}", "survey_summary.json"])
        if p.get("ab", {}).get("n_per_arm"):
            res.append(["A/B test sample size per arm", f"{p['ab']['n_per_arm']:,}", "prd_numbers.json → ab.n_per_arm"])
        story.append(table(res, [70, 55, 52]))
    else:
        story.append(Paragraph("<b>No real results yet.</b> The Instacart data has not been run through the pipeline, so this "
                               "report contains no findings. Numbers appear here automatically after "
                               "<font face='Courier'>python analysis/run_analysis.py --data-dir data/instacart</font>.", body))

    if test_rows:
        story += [Paragraph("Pipeline verification (synthetic data, values not shown)", h2),
                  Paragraph("Every stage was run end to end on a small synthetic dataset shaped like Instacart, "
                            "to prove the code works before the real data is added.", body), Spacer(1, 4),
                  table([["Check", "Result", "Detail"]] + test_rows, [80, 20, 77])]

    story += [Paragraph("Next steps", h2)]
    nxt = [r[1] for r in status_rows[1:] if r[2] != done]
    story.append(Paragraph("<br/>".join(f"• {x}" for x in nxt) if nxt else "None. All steps complete.", body))
    story += [Spacer(1, 10), Paragraph("Caveats: Instacart is US grocery data from 2017 with users who all have 4+ orders, "
                                       "so it shows behaviour patterns, not Indian market size. It has no calendar dates "
                                       "(no true DAU) and no app events (cart abandonment comes from the survey).", small)]

    out = ROOT / "docs" / "project_report.pdf"
    out.parent.mkdir(exist_ok=True)
    SimpleDocTemplate(str(out), pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm,
                      topMargin=14 * mm, bottomMargin=14 * mm,
                      title="Smart Reorder project report").build(story)
    print(f"-> {out}  (overall: {overall})")
    for row in test_rows:
        print("  ", row[1], row[0])


if __name__ == "__main__":
    main()
