import csv
import tracemalloc
from collections import defaultdict

FILE = "sales_2026201204.csv"


def read_rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        next(reader)          # başlıq sətrini keç
        for row in reader:
            yield row         # sətri ver, dayan, növbəti sorğuda davam et


def main():
    tracemalloc.start()

    totals = defaultdict(float)   # (category, store) -> cəm
    bad_count = 0                 # vergüllü amount sayı
    bad_sum = 0.0                 # onların məbləğlərinin cəmi
    total_rows = 0

    for row in read_rows(FILE):
        total_rows += 1
        category = row[1]
        store = row[2]
        raw = row[3]

        try:
            amount = float(raw)
        except ValueError:
            bad_count += 1
            amount = float(raw.replace(",", "."))
            bad_sum += amount

        totals[(category, store)] += amount

    peak_mb = tracemalloc.get_traced_memory()[1] / 1024 / 1024

    print("Ümumi sətir:", total_rows)
    print("Çevrilməyən sətir sayı:", bad_count)
    print("Onların məbləği (fixed_sum):", round(bad_sum, 2))
    print("Peak yaddaş (MB):", round(peak_mb, 2))
    for key in sorted(totals):
        print(key, round(totals[key], 2))


main()