#!/usr/bin/env python3
"""Usage: backtest.py [cache.csv] [last_year, default 2025]

Experiment 004: does a 10-day mean forecast daily global M>=4.5 counts better than a 365-day mean?"""
import csv, io, sys, urllib.request, datetime as dt
from collections import Counter
from pathlib import Path
from statistics import mean, pvariance

CACHE = Path(sys.argv[1] if len(sys.argv) > 1 else "counts.csv")
LAST = int(sys.argv[2]) if len(sys.argv) > 2 else 2025
START, END = dt.date(2021, 1, 1), dt.date(LAST + 1, 1, 1)

def load():
    if CACHE.exists():
        return [(dt.date.fromisoformat(d), int(n)) for d, n in csv.reader(CACHE.open())]
    c = Counter()
    for y in range(2021, LAST + 1):
        url = ("https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&minmagnitude=4.5"
               f"&eventtype=earthquake&starttime={y}-01-01&endtime={y}-12-31T23:59:59.999")
        with urllib.request.urlopen(url, timeout=120) as r:
            rows = list(csv.DictReader(io.StringIO(r.read().decode())))
        assert len(rows) < 20000
        c.update(row["time"][:10] for row in rows)
    days = [START + dt.timedelta(i) for i in range((END - START).days)]
    out = [(d, c[d.isoformat()]) for d in days]
    csv.writer(CACHE.open("w")).writerows(out)
    return out

data = load()
n = [v for _, v in data]
test = [i for i, (d, _) in enumerate(data) if d.year >= 2022]
vals = [n[i] for i in test]
print(f"days={len(vals)} mean={mean(vals):.2f} var/mean={pvariance(vals)/mean(vals):.2f} max={max(vals)}")

def f(i, k): return mean(n[i-k:i])
methods = {"10d": lambda i: f(i, 10), "365d": lambda i: f(i, 365),
           "30d": lambda i: f(i, 30), "blend": lambda i: 0.5*f(i, 10)+0.5*f(i, 365)}
for label, idx in [(str(y), [i for i in test if data[i][0].year == y]) for y in range(2022, LAST + 1)] + [("all", test)]:
    print(label, " ".join(f"{m}={mean(abs(fn(i)-n[i]) for i in idx):.3f}" for m, fn in methods.items()))
print("RMSE all", " ".join(f"{m}={mean((fn(i)-n[i])**2 for i in test)**0.5:.3f}" for m, fn in methods.items()))
print("10d closer on", f"{mean(abs(f(i,10)-n[i]) < abs(f(i,365)-n[i]) for i in test):.1%}", "of days")
