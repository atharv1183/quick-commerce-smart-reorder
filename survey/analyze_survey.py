"""Summarise the Google Form CSV export.

    python survey/analyze_survey.py survey/responses.csv
    python survey/analyze_survey.py survey/fixture/responses.csv    # test only

Outputs (in results/):
    survey_summary.json     headline numbers
    survey_counts.csv       every option count, per question
    survey_open_text.csv    Q13 answers with an auto theme tag -> REVIEW BY HAND
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "survey"))
from questions import QUESTIONS  # noqa: E402

MARKER = "FIXTURE_DO_NOT_USE.txt"

# First-pass keyword coding for open text. Always read the answers yourself and fix tags.
THEMES = {
    "fees": r"fee|charge|handling|delivery cost|surge|platform",
    "out_of_stock": r"out of stock|unavailable|not available|stock",
    "price_compare": r"cheap|price|compar|expensive|costly|discount|offer|coupon",
    "slow_delivery": r"late|slow|time|minutes|eta|delay",
    "effort_rebuild_cart": r"find|search|again|long time|every time|add everything|tedious|remember",
    "payment": r"payment|upi|failed|card",
    "min_order": r"minimum|min order",
}


def col_for(df: pd.DataFrame, qid: str) -> str:
    for c in df.columns:
        if c.strip().startswith(qid + "."):
            return c
    raise SystemExit(f"Column for {qid} not found. Did you copy question titles exactly from survey/questions.py?")


def share(mask: pd.Series) -> float:
    return round(float(mask.mean()), 4) if len(mask) else 0.0


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", type=Path)
    ap.add_argument("--out-dir", type=Path, default=ROOT / "results")
    args = ap.parse_args()

    df = pd.read_csv(args.csv, dtype=str).fillna("")
    is_fixture = (args.csv.parent / MARKER).exists()
    n = len(df)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    counts_rows = []
    per_q = {}
    for q in QUESTIONS:
        if q["type"] == "text":
            continue
        c = col_for(df, q["id"])
        answered = df[df[c].str.strip() != ""]
        if q["type"] == "checkbox":
            exploded = answered[c].str.split(", ").explode().str.strip()
        else:
            exploded = answered[c].str.strip()
        vc = exploded.value_counts()
        per_q[q["id"]] = {"answered": len(answered), "counts": {k: int(v) for k, v in vc.items()}}
        for opt, cnt in vc.items():
            counts_rows.append({"question": q["title"], "option": opt, "count": int(cnt),
                                "share_of_respondents_answering": round(cnt / max(len(answered), 1), 4)})
    pd.DataFrame(counts_rows).to_csv(args.out_dir / "survey_counts.csv", index=False)

    q5 = df[col_for(df, "Q5")]
    abandoners = df[q5.str.startswith("Yes")]
    n_ab = len(abandoners)

    def ranked(qid: str, base: pd.DataFrame, top: int = 5):
        c = col_for(df, qid)
        s = base[c].str.split(", ").explode().str.strip()
        s = s[(s != "") & (s != "Other")]
        vc = s.value_counts().head(top)
        return [{"reason": k, "count": int(v), "share": round(v / max(len(base), 1), 4)} for k, v in vc.items()]

    q8 = df[col_for(df, "Q8")]
    switchers = df[q8 != "No"]
    q10 = df[col_for(df, "Q10")]
    q11 = df[col_for(df, "Q11")]
    q12 = pd.to_numeric(df[col_for(df, "Q12")], errors="coerce")

    # Open text, auto-tagged
    q13c = col_for(df, "Q13")
    texts = df[[q13c]].rename(columns={q13c: "answer"})
    texts = texts[texts.answer.str.strip() != ""].copy()
    texts["auto_themes"] = texts.answer.apply(
        lambda t: ";".join(k for k, rx in THEMES.items() if re.search(rx, t, re.I)) or "uncoded")
    texts["your_theme_after_review"] = ""
    ot_path = args.out_dir / "survey_open_text.csv"
    reviewed_counts, n_changed = None, None
    prev = pd.read_csv(ot_path, dtype=str).fillna("") if ot_path.exists() else None
    if prev is not None and (prev.get("your_theme_after_review", pd.Series(dtype=str)).str.strip() != "").any():
        # Never overwrite hand-coding: keep the reviewed file and count YOUR themes.
        texts = prev
        rev = prev[prev.your_theme_after_review.str.strip() != ""]
        reviewed_counts = rev.your_theme_after_review.str.split(r"[;,]").explode().str.strip().value_counts().to_dict()
        n_changed = int((rev.your_theme_after_review.str.strip() != rev.auto_themes.str.strip()).sum())
        print(f"Kept your hand-coded {ot_path.name}: {len(rev)} of {len(prev)} answers reviewed, {n_changed} auto tags changed.")
    else:
        texts.to_csv(ot_path, index=False)
    theme_counts = texts.auto_themes.str.split(";").explode().value_counts().to_dict()

    summary = {
        "_meta": {"source": str(args.csv), "is_fixture": is_fixture},
        "n_responses": n,
        "abandon": {
            "n_abandoned_last_30d": n_ab,
            "abandon_rate": share(q5.str.startswith("Yes")),
            "abandon_several_times_rate": share(q5 == "Yes - several times"),
            "top_reasons_all": ranked("Q6", abandoners),
            "top_reason_biggest": ranked("Q7", abandoners, top=3),
        },
        "switching": {
            "switched_or_multi_app_rate": share(q8 != "No"),
            "switched_rate": share(q8 == "Yes"),
            "top_switch_reasons": ranked("Q9", switchers),
        },
        "repeat_behaviour": {
            "share_more_than_half_repeat_items": share(q10.isin(["Almost all", "More than half"])),
            "share_cart_build_over_5_min": share(q11.isin(["5-10 minutes", "More than 10 minutes"])),
        },
        "smart_reorder_interest": {
            "mean_1_to_5": round(float(q12.mean()), 2) if q12.notna().any() else None,
            "top2box_rate": share(q12 >= 4),
        },
        "open_text": {"n_answers": len(texts), "auto_theme_counts": theme_counts,
                      "reviewed_theme_counts": reviewed_counts, "n_auto_tags_changed": n_changed},
        "per_question": per_q,
    }
    (args.out_dir / "survey_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"{n} responses ({n_ab} abandoned a cart in the last 30 days)")
    print("Top abandonment reasons:")
    for r in summary["abandon"]["top_reasons_all"]:
        print(f"  {r['share']:>6.0%}  {r['reason']}")
    print(f"-> {args.out_dir / 'survey_summary.json'}")
    if n < 30:
        print(f"\nWARNING: only {n} responses. Collect at least 30 before quoting results.")
    if is_fixture:
        print("\n*** FIXTURE DATA: synthetic answers. Do NOT quote these numbers. ***")
    print("\nNext: open results/survey_open_text.csv and fill 'your_theme_after_review' by hand.")


if __name__ == "__main__":
    main()
