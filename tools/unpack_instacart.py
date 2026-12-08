"""Unpack the Kaggle Instacart download into data/instacart/.

    python tools/unpack_instacart.py path/to/instacart-market-basket-analysis.zip

Handles Kaggle's zip-of-zips layout (orders.csv.zip inside the main zip) and
extracts ONLY the 6 expected CSVs by name, so nothing else in the archive is written.
"""
from __future__ import annotations

import io
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "instacart"
WANTED = {"orders.csv", "order_products__prior.csv", "order_products__train.csv",
          "products.csv", "aisles.csv", "departments.csv"}


def walk(zf: zipfile.ZipFile, found: dict) -> None:
    for info in zf.infolist():
        name = Path(info.filename).name
        if info.filename.startswith("__MACOSX") or info.is_dir():
            continue
        if name in WANTED and name not in found:
            with zf.open(info) as src, (OUT / name).open("wb") as dst:
                while chunk := src.read(1 << 20):
                    dst.write(chunk)
            found[name] = (OUT / name).stat().st_size
        elif name.endswith(".csv.zip") and name[:-4] in WANTED and name[:-4] not in found:
            with zipfile.ZipFile(io.BytesIO(zf.read(info))) as inner:
                walk(inner, found)


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    OUT.mkdir(parents=True, exist_ok=True)
    found: dict[str, int] = {}
    with zipfile.ZipFile(sys.argv[1]) as zf:
        walk(zf, found)
    for n in sorted(WANTED):
        print(f"  {'OK ' if n in found else 'MISSING'} {n:<28} {found.get(n, 0) / 1e6:8.1f} MB")
    if len(found) < len(WANTED):
        raise SystemExit("Some files are missing. Is this the full competition download?")
    print(f"-> {OUT}\nNext: python analysis/run_analysis.py --data-dir data/instacart")


if __name__ == "__main__":
    main()
