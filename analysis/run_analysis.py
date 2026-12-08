"""Run every SQL file in analysis/sql against the Instacart CSVs and save results.

Usage:
    python analysis/run_analysis.py --data-dir data/instacart
    python analysis/run_analysis.py --data-dir data/fixture      # pipeline test only

Outputs (in results/):
    <query_name>.csv   one file per SQL query
    metrics.json       headline numbers + provenance (source, row counts, run time)
"""
from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
SQL_DIR = ROOT / "analysis" / "sql"
FIXTURE_MARKER = "FIXTURE_DO_NOT_USE.txt"

REQUIRED = [
    "orders.csv",
    "order_products__prior.csv",
    "order_products__train.csv",
    "products.csv",
    "aisles.csv",
    "departments.csv",
]

# Single-row queries whose columns become headline metrics.
HEADLINE = {
    "01_dataset_overview": "dataset",
    "02_order_frequency": "frequency",
    "03_repeat_rate": "repeat",
    "04_basket_size": "basket",
    "08_smart_reorder_backtest": "backtest",
}


def load(con: duckdb.DuckDBPyConnection, data_dir: Path) -> None:
    def csv(name: str) -> str:
        return (data_dir / name).as_posix()

    con.execute(f"CREATE OR REPLACE TABLE orders      AS SELECT * FROM read_csv_auto('{csv('orders.csv')}')")
    con.execute(f"CREATE OR REPLACE TABLE products    AS SELECT * FROM read_csv_auto('{csv('products.csv')}')")
    con.execute(f"CREATE OR REPLACE TABLE aisles      AS SELECT * FROM read_csv_auto('{csv('aisles.csv')}')")
    con.execute(f"CREATE OR REPLACE TABLE departments AS SELECT * FROM read_csv_auto('{csv('departments.csv')}')")
    con.execute(
        "CREATE OR REPLACE TABLE op AS "
        f"SELECT * FROM read_csv_auto('{csv('order_products__prior.csv')}') "
        "UNION ALL "
        f"SELECT * FROM read_csv_auto('{csv('order_products__train.csv')}')"
    )


def to_py(v):
    """DuckDB/NumPy scalars -> plain JSON-safe Python."""
    if v is None:
        return None
    if hasattr(v, "item"):
        v = v.item()
    if isinstance(v, float):
        return int(v) if v.is_integer() and abs(v) >= 1 else round(v, 6)
    return v


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True, type=Path)
    ap.add_argument("--out-dir", default=ROOT / "results", type=Path)
    ap.add_argument("--min-orders", type=int, default=None,
                    help="min times a product was ordered to appear in top items (default 1000, or 5 for fixtures)")
    ap.add_argument("--threshold", type=float, default=0.4,
                    help="'usual basket' rule: item bought in >= this share of past orders")
    ap.add_argument("--memory-limit", default="6GB",
                    help="DuckDB RAM cap; past it, work spills to disk in .tmp/. Lower to 3GB on an 8 GB laptop.")
    ap.add_argument("--threads", type=int, default=None, help="fewer threads = less RAM (try 2 if you hit out-of-memory)")
    args = ap.parse_args()

    data_dir: Path = args.data_dir.resolve()
    missing = [f for f in REQUIRED if not (data_dir / f).exists()]
    if missing:
        raise SystemExit(f"Missing files in {data_dir}: {missing}\nSee README step 1 for the download.")

    is_fixture = (data_dir / FIXTURE_MARKER).exists()
    min_orders = args.min_orders or (5 if is_fixture else 1000)
    params = {"min_orders": str(min_orders), "threshold": str(args.threshold)}

    out: Path = args.out_dir
    out.mkdir(parents=True, exist_ok=True)

    con = duckdb.connect()  # in-memory tables; spills to .tmp/ past the memory limit
    con.execute("SET preserve_insertion_order = false")
    con.execute(f"SET memory_limit = '{args.memory_limit}'")
    con.execute(f"SET temp_directory = '{(ROOT / '.tmp').as_posix()}'")
    if args.threads:
        con.execute(f"SET threads = {args.threads}")
    t0 = time.time()
    print(f"Loading CSVs from {data_dir} ...")
    load(con, data_dir)
    print(f"  loaded in {time.time() - t0:.1f}s")

    metrics: dict = {
        "_meta": {
            "source": "FIXTURE (synthetic, for testing only)" if is_fixture else "Instacart Market Basket Analysis 2017 (Kaggle community copy: psparks/instacart-market-basket-analysis)",
            "is_fixture": is_fixture,
            "data_dir": data_dir.relative_to(ROOT).as_posix() if data_dir.is_relative_to(ROOT) else data_dir.name,
            "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "params": {"min_orders": min_orders, "threshold": args.threshold},
        }
    }

    for sql_file in sorted(SQL_DIR.glob("*.sql")):
        name = sql_file.stem
        sql = sql_file.read_text(encoding="utf-8")
        for k, v in params.items():
            sql = sql.replace("{{" + k + "}}", v)
        t = time.time()
        df = con.execute(sql).df()
        df.to_csv(out / f"{name}.csv", index=False)
        print(f"  {name:<32} {len(df):>6} rows  {time.time() - t:5.1f}s")
        if name in HEADLINE:
            metrics[HEADLINE[name]] = {col: to_py(df[col].iloc[0]) for col in df.columns}

    # A few derived findings that are handy in the PRD (all computed, none typed in).
    cart = con.execute(
        f"SELECT * FROM read_csv_auto('{(out / '07_cart_position.csv').as_posix()}')"
    ).df()
    first5 = cart[cart.cart_position <= 5]
    later = cart[cart.cart_position > 5]
    metrics["cart_position"] = {
        "reorder_rate_positions_1_5": to_py((first5.reorder_rate * first5.lines).sum() / first5.lines.sum()),
        "reorder_rate_positions_6_plus": to_py((later.reorder_rate * later.lines).sum() / later.lines.sum()) if len(later) else None,
    }
    lapse = con.execute(
        f"SELECT * FROM read_csv_auto('{(out / '06b_lapse_by_order_number.csv').as_posix()}')"
    ).df()
    worst = lapse.sort_values("lapse_rate_30d_plus", ascending=False).iloc[0]
    metrics["dropoff"] = {
        "highest_lapse_order_number": to_py(worst.order_number_bucket),
        "highest_lapse_rate": to_py(worst.lapse_rate_30d_plus),
        "lapse_rate_order_2": to_py(lapse.loc[lapse.order_number_bucket == 2, "lapse_rate_30d_plus"].squeeze()) if (lapse.order_number_bucket == 2).any() else None,
        "lapse_rate_order_20_plus": to_py(lapse.loc[lapse.order_number_bucket == 20, "lapse_rate_30d_plus"].squeeze()) if (lapse.order_number_bucket == 20).any() else None,
    }

    (out / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(f"\nDone in {time.time() - t0:.1f}s -> {out / 'metrics.json'}")
    if is_fixture:
        print("\n*** FIXTURE DATA: these numbers are synthetic. Do NOT put them in your PRD or CV. ***")


if __name__ == "__main__":
    main()
