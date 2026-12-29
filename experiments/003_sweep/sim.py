#!/usr/bin/env python3
"""Experiment 003: sweep oxide retention x budget; is cumulative inequality explained by temporal lock-in?"""
import random
import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
import importlib.util  # noqa: E402


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# 002 does `from sim import ...`, so register 001 under the name "sim" first.
exp001 = _load("sim", HERE.parent / "001_wet_dry_memory" / "sim.py")
exp002 = _load("exp002", HERE.parent / "002_budget" / "sim.py")
gini, morans_i, pearson, sigmoid = exp001.gini, exp001.morans_i, exp001.pearson, exp001.sigmoid


def run(kind, budget, retention, n=20, cycles=30, seed=42):
    rng = random.Random(seed)
    oxide = [[0.0] * n for _ in range(n)]
    cum = [[0.0] * n for _ in range(n)]
    nbrs = [[exp002.ring(r, c, n, 1) for c in range(n)] for r in range(n)]
    gain = {"spreading": 1.8, "inhibition": -2.2}[kind]
    prev, pers = None, []
    for t in range(cycles):
        drive = [[1.8 * oxide[r][c] + rng.gauss(0, 0.45) for c in range(n)] for r in range(n)]
        act = [[sigmoid(drive[r][c] - 0.5) for c in range(n)] for r in range(n)]
        for _ in range(3):
            f = [[drive[r][c] - 0.5 + gain * mean(act[a][b] for a, b in nbrs[r][c]) for c in range(n)] for r in range(n)]
            off = exp002.solve_offset([x for row in f for x in row], exp002.BUDGET) if budget else 0.0
            act = [[sigmoid(f[r][c] - off) for c in range(n)] for r in range(n)]
        flat = [x for row in act for x in row]
        if prev is not None and t >= cycles - 10:
            pers.append(pearson(prev, flat))
        prev = flat
        for r in range(n):
            for c in range(n):
                cum[r][c] += act[r][c]
                oxide[r][c] = min(2.5, retention * oxide[r][c] + 0.55 * act[r][c])
    fc = [x for row in cum for x in row]
    return gini(fc), morans_i(cum), mean(pers)


def spearman(xs, ys):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        for k, i in enumerate(order):
            r[i] = float(k)
        return r
    return pearson(ranks(xs), ranks(ys))


def main():
    rows = []
    print(f"{'kind':<11} {'budget':>6} {'ret':>5} {'gini':>7} {'moran':>7} {'persist':>8}")
    for kind in ("inhibition", "spreading"):
        for budget in (False, True):
            for ret in (0.0, 0.5, 0.75, 0.9, 0.97):
                g, m, p = run(kind, budget, ret)
                rows.append((g, p))
                print(f"{kind:<11} {str(budget):>6} {ret:>5.2f} {g:>7.3f} {m:>7.3f} {p:>8.3f}")
    gs, ps = [r[0] for r in rows], [r[1] for r in rows]
    print(f"\nSpearman(persist, gini) = {spearman(ps, gs):.3f}")


if __name__ == "__main__":
    main()
