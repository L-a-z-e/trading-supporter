"""results.csv를 읽어 작업마다 중앙값을 비교한다. DB들이 돌려준 값이 다르면 멈춘다."""

import csv
import math
from collections import defaultdict
from pathlib import Path
from statistics import median

times = defaultdict(list)
checks = defaultdict(list)
with open(Path(__file__).with_name("results.csv")) as file:
    for row in csv.DictReader(file):
        times[row["work"], row["db"]].append(float(row["ms"]))
        checks[row["work"], row["db"]].append((row["round"], row["check"]))

print("중앙값 (느린 5%), 밀리초. 배수는 MySQL을 1로 본 중앙값")
for work in dict.fromkeys(work for work, _ in times):
    base = median(times[work, "mysql"])
    print(work)
    for db in ("mysql", "postgres", "postgres_by_day", "postgres_repacked"):
        if checks[work, db] != checks[work, "mysql"]:
            raise SystemExit(f"{work}: {db}가 돌려준 값이 MySQL과 다르다")
        values = sorted(times[work, db])
        slow = values[math.ceil(len(values) * 0.95) - 1]
        print(f"  {db:<18}{median(values):9.1f} ({slow:7.1f}) {median(values) / base:6.2f}배")
