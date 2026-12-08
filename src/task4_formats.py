import os
import statistics
import time

import pandas as pd

CSV = "sales_2026201204.csv"
JSONL = "sales_2026201204.jsonl"
PQ_SNAPPY = "sales_snappy.parquet"
PQ_ZSTD = "sales_zstd.parquet"


def median_time(fn, runs=3):
    times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def mb(path):
    return os.path.getsize(path) / 1024 / 1024


# 1) CSV-ni oxu, amount-u düzəlt
df = pd.read_csv(CSV, dtype={"amount": str}, encoding="utf-8")
df["amount"] = df["amount"].str.replace(",", ".", regex=False).astype(float)

# 2) Yazma
write_jsonl = lambda: df.to_json(JSONL, orient="records", lines=True, force_ascii=False)
write_snappy = lambda: df.to_parquet(PQ_SNAPPY, compression="snappy", index=False)
write_zstd = lambda: df.to_parquet(PQ_ZSTD, compression="zstd", index=False)

# 3) Tam oxuma
read_jsonl = lambda: pd.read_json(JSONL, lines=True, convert_dates=False)
read_pq = lambda p: pd.read_parquet(p)

# 4) Yalnız amount oxuma
amount_jsonl = lambda: pd.read_json(JSONL, lines=True, convert_dates=False)["amount"]
amount_pq = lambda p: pd.read_parquet(p, columns=["amount"])

rows = []

w = median_time(write_jsonl)
rows.append(("JSON Lines", mb(JSONL), w,
             median_time(read_jsonl), median_time(amount_jsonl)))

w = median_time(write_snappy)
rows.append(("Parquet snappy", mb(PQ_SNAPPY), w,
             median_time(lambda: read_pq(PQ_SNAPPY)),
             median_time(lambda: amount_pq(PQ_SNAPPY))))

w = median_time(write_zstd)
rows.append(("Parquet zstd", mb(PQ_ZSTD), w,
             median_time(lambda: read_pq(PQ_ZSTD)),
             median_time(lambda: amount_pq(PQ_ZSTD))))

print(f"CSV ölçüsü: {mb(CSV):.2f} MB")
print("| Format | Ölçü (MB) | Yazma (s) | Tam oxuma (s) | Yalnız amount (s) |")
print("|---|---|---|---|---|")
for name, size, wt, rt, at in rows:
    print(f"| {name} | {size:.2f} | {wt:.2f} | {rt:.2f} | {at:.2f} |")