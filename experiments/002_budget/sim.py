#!/usr/bin/env python3
"""
Experiment 002: does a shared anodic budget (conservation) rescue spatial memory?

Reuses the lattice from Experiment 001 but, in budgeted modes, solves a global
threshold offset each equilibration step so mean activity equals BUDGET.
Also tests radius-2 inhibition without a budget.
"""
import math
import random
import sys
from statistics import mean
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "001_wet_dry_memory"))
from sim import neighbors4, gini, morans_i, pearson, sigmoid  # noqa: E402

BUDGET = 0.25


def ring(r, c, n, radius):
    out = []
    for dr in range(-radius, radius + 1):
        for dc in range(-radius, radius + 1):
            if (dr or dc) and abs(dr) + abs(dc) <= radius:
                out.append(((r + dr) % n, (c + dc) % n))
    return out


def solve_offset(fields, target):
    lo, hi = -30.0, 30.0
    for _ in range(50):
        mid = (lo + hi) / 2
        m = mean(sigmoid(f - mid) for f in fields)
        if m > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def run(coupling_kind, budget, radius=1, n=20, cycles=30, seed=42):
    rng = random.Random(seed)
    oxide = [[0.0] * n for _ in range(n)]
    cum = [[0.0] * n for _ in range(n)]
    prev, persist = None, 0.0
    nbrs = [[ring(r, c, n, radius) for c in range(n)] for r in range(n)]
    gain = {"spreading": 1.8, "inhibition": -2.2, "none": 0.0}[coupling_kind]

    for _ in range(cycles):
        drive = [[1.8 * oxide[r][c] + rng.gauss(0, 0.45) for c in range(n)] for r in range(n)]
        act = [[sigmoid(drive[r][c] - 0.5) for c in range(n)] for r in range(n)]
        for _step in range(3):
            fields = [[drive[r][c] - 0.5 + gain * mean(act[a][b] for a, b in nbrs[r][c])
                       for c in range(n)] for r in range(n)]
            off = solve_offset([x for row in fields for x in row], BUDGET) if budget else 0.0
            act = [[sigmoid(fields[r][c] - off) for c in range(n)] for r in range(n)]
        flat = [x for row in act for x in row]
        if prev is not None:
            persist = pearson(prev, flat)
        prev = flat
        for r in range(n):
            for c in range(n):
                cum[r][c] += act[r][c]
                oxide[r][c] = min(2.5, 0.75 * oxide[r][c] + 0.55 * act[r][c])

    fc = [x for row in cum for x in row]
    k = len(fc) // 10
    return gini(fc), morans_i(cum), sum(sorted(fc, reverse=True)[:k]) / sum(fc), persist, min(fc), max(fc)


def main():
    cases = [
        ("spreading+budget", "spreading", True, 1),
        ("inhibition+budget", "inhibition", True, 1),
        ("inhibition_r2", "inhibition", False, 2),
        ("inhibition_r2+budget", "inhibition", True, 2),
        ("none+budget", "none", True, 1),
    ]
    print(f"{'mode':<22} {'gini':>7} {'moran_I':>9} {'top10%':>8} {'persist':>9} {'min..max':>15}")
    print("-" * 76)
    for name, kind, b, rad in cases:
        g, m, t, p, lo, hi = run(kind, b, rad)
        print(f"{name:<22} {g:>7.3f} {m:>9.3f} {t:>7.1%} {p:>9.3f} {lo:>6.1f}..{hi:<6.1f}")


if __name__ == "__main__":
    main()
