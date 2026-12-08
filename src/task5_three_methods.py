import csv
import json
import sys
import time
from collections import defaultdict

import duckdb
import pandas as pd
import psutil

CSV = "sales_2026201204.csv"
METHODS = ["generator", "pandas", "duckdb"]


def read_rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            yield row


def by_generator():
    totals = defaultdict(float)
    for row in read_rows(CSV):
        totals[(row[1], row[2])] += float(row[3].replace(",", "."))
    return totals


def by_pandas():
    totals = defaultdict(float)
    for chunk in pd.read_csv(CSV, dtype={"amount": str}, chunksize=100_000,
                             encoding="utf-8"):
        chunk["amount"] = chunk["amount"].str.replace(",", ".", regex=False).astype(float)
        part = chunk.groupby(["category", "store"])["amount"].sum()
        for key, value in part.items():
            totals[key] += value
    return totals


def by_duckdb():
    sql = f"""
        SELECT category, store,
               SUM(CAST(REPLACE(amount, ',', '.') AS DOUBLE)) AS total
        FROM read_csv('{CSV}', header=true, types={{'amount': 'VARCHAR'}})
        GROUP BY category, store
    """
    return {(c, s): t for c, s, t in duckdb.sql(sql).fetchall()}


def run(method):
    funcs = {"generator": by_generator, "pandas": by_pandas, "duckdb": by_duckdb}
    proc = psutil.Process()
    base_mb = proc.memory_info().rss / 1024 / 1024

    t0 = time.perf_counter()
    totals = funcs[method]()
    elapsed = time.perf_counter() - t0

    info = proc.memory_info()
    peak_mb = getattr(info, "peak_wset", info.rss) / 1024 / 1024

    out = {f"{k[0]}|{k[1]}": v for k, v in totals.items()}
    with open(f"out_{method}.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)

    print(f"{method}: {elapsed:.2f} s | əlavə yaddaş ≈ {peak_mb - base_mb:.1f} MB "
          f"| qrup sayı: {len(totals)}")


def compare():
    data = {}
    for m in METHODS:
        with open(f"out_{m}.json", encoding="utf-8") as f:
            data[m] = json.load(f)
    base = data["generator"]
    for m in ["pandas", "duckdb"]:
        diff = max(abs(base[k] - data[m][k]) for k in base)
        print(f"generator vs {m}: ən böyük fərq = {diff:.10f}")


if sys.argv[1] == "compare":
    compare()
else:
    run(sys.argv[1])