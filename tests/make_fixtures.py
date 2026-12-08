"""Generate SMALL SYNTHETIC data shaped like Instacart + a fake survey export.

This exists only to test that the pipeline runs end to end before you have the
real data. Every output folder gets a FIXTURE_DO_NOT_USE.txt marker, and the
CV/PRD scripts refuse to use anything carrying that marker.

    python tests/make_fixtures.py
"""
from __future__ import annotations

import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "fixture"
SURVEY = ROOT / "survey" / "fixture"
MARKER = "FIXTURE_DO_NOT_USE.txt"
rng = random.Random(42)


def write(path: Path, header: list[str], rows) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def make_instacart(n_users: int = 400, n_products: int = 250) -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / MARKER).write_text("Synthetic test data. Never quote these numbers.\n")
    depts = ["produce", "dairy eggs", "snacks", "beverages", "frozen", "pantry", "bakery", "household"]
    write(DATA / "departments.csv", ["department_id", "department"], [(i + 1, d) for i, d in enumerate(depts)])
    write(DATA / "aisles.csv", ["aisle_id", "aisle"], [(i + 1, f"aisle {i + 1}") for i in range(20)])
    write(
        DATA / "products.csv",
        ["product_id", "product_name", "aisle_id", "department_id"],
        [(p, f"Test Product {p}", rng.randint(1, 20), rng.randint(1, len(depts))) for p in range(1, n_products + 1)],
    )

    orders, prior, train = [], [], []
    oid = 0
    for u in range(1, n_users + 1):
        n_orders = rng.randint(4, 40)
        staples = rng.sample(range(1, n_products + 1), rng.randint(3, 8))
        seen: set[int] = set()
        last_set = rng.choices(["train", "test"], weights=[4, 1])[0]
        for k in range(1, n_orders + 1):
            oid += 1
            eval_set = last_set if k == n_orders else "prior"
            gap = None if k == 1 else min(30, max(0, int(rng.expovariate(1 / 9))))
            orders.append((oid, u, eval_set, k, rng.randint(0, 6), rng.randint(7, 22), gap))
            if eval_set == "test":
                continue
            basket = [p for p in staples if rng.random() < 0.6]
            basket += rng.sample(range(1, n_products + 1), rng.randint(1, 8))
            basket = list(dict.fromkeys(basket))
            target = prior if eval_set == "prior" else train
            for pos, p in enumerate(basket, start=1):
                target.append((oid, p, pos, 1 if p in seen else 0))
            seen.update(basket)

    write(DATA / "orders.csv",
          ["order_id", "user_id", "eval_set", "order_number", "order_dow", "order_hour_of_day", "days_since_prior_order"],
          [(*o[:6], "" if o[6] is None else float(o[6])) for o in orders])
    hdr = ["order_id", "product_id", "add_to_cart_order", "reordered"]
    write(DATA / "order_products__prior.csv", hdr, prior)
    write(DATA / "order_products__train.csv", hdr, train)
    print(f"Instacart-shaped fixture -> {DATA}  ({len(orders)} orders, {len(prior) + len(train)} lines)")


def make_survey(n: int = 36) -> None:
    import sys
    sys.path.insert(0, str(ROOT / "survey"))
    from questions import QUESTIONS  # noqa: E402

    SURVEY.mkdir(parents=True, exist_ok=True)
    (SURVEY / MARKER).write_text("Synthetic test data. Never quote these numbers.\n")
    header = ["Timestamp"] + [q["title"] for q in QUESTIONS]
    texts = [
        "Delivery fee was added at the end so I left",
        "Milk was out of stock, ordered from another app",
        "Was comparing prices across two apps",
        "Took too long to find everything again",
        "",
    ]
    rows = []
    for i in range(n):
        row = [f"2026/12/0{1 + i % 7} 10:00:00 AM GMT+5:30"]
        for q in QUESTIONS:
            if q["type"] == "checkbox":
                row.append(", ".join(rng.sample(q["options"], rng.randint(1, 3))))
            elif q["type"] in ("single", "scale"):
                row.append(rng.choice(q["options"]))
            else:
                row.append(rng.choice(texts))
        rows.append(row)
    write(SURVEY / "responses.csv", header, rows)
    print(f"Survey fixture -> {SURVEY / 'responses.csv'}  ({n} fake responses)")


if __name__ == "__main__":
    make_instacart()
    make_survey()
