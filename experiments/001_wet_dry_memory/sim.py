#!/usr/bin/env python3
"""
Experiment 001: Spatial Memory in Coupled Wet-Dry Cycling.

Compares three 20x20 lattice models over 30 wet-dry cycles:
  A) memoryless: each wet cycle starts from fresh uniform surface + noise
  B) cathodic_protection: persistent oxide biases future anodes, while active
     anodes electrochemically suppress their 4 orthogonal neighbors
  C) local_spreading: persistent oxide biases future anodes, and active
     anodes activate their 4 orthogonal neighbors
"""

import math
import random
from statistics import mean


def neighbors4(r, c, n):
    return [
        ((r - 1) % n, c),
        ((r + 1) % n, c),
        (r, (c - 1) % n),
        (r, (c + 1) % n),
    ]


def gini(values):
    vals = sorted(max(0.0, v) for v in values)
    total = sum(vals)
    if total == 0:
        return 0.0
    n = len(vals)
    weighted = sum((i + 1) * v for i, v in enumerate(vals))
    return (2.0 * weighted) / (n * total) - (n + 1.0) / n


def morans_i(grid):
    n = len(grid)
    flat = [grid[r][c] for r in range(n) for c in range(n)]
    mu = mean(flat)
    denom = sum((x - mu) ** 2 for x in flat)
    if denom < 1e-12:
        return 0.0
    num = 0.0
    w_sum = 0.0
    for r in range(n):
        for c in range(n):
            diff_i = grid[r][c] - mu
            for nr, nc in neighbors4(r, c, n):
                num += diff_i * (grid[nr][nc] - mu)
                w_sum += 1.0
    return (len(flat) / w_sum) * (num / denom)


def pearson(xs, ys):
    mx, my = mean(xs), mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx < 1e-12 or dy < 1e-12:
        return 0.0
    return num / (dx * dy)


def sigmoid(x):
    return 1.0 / (1.0 + math.exp(-max(-20.0, min(20.0, x))))


def run_mode(mode, n=20, cycles=30, seed=42):
    rng = random.Random(seed)
    oxide = [[0.0] * n for _ in range(n)]
    cumulative = [[0.0] * n for _ in range(n)]
    prev_activity = None
    last_persistence = 0.0

    for _ in range(cycles):
        # Initial wet-phase anodic drive from prior oxide + micro-noise
        drive = [[0.0] * n for _ in range(n)]
        for r in range(n):
            for c in range(n):
                mem = 0.0 if mode == "memoryless" else oxide[r][c]
                drive[r][c] = 1.8 * mem + rng.gauss(0.0, 0.45)

        # Coupling pass during wet phase (3 fast equilibration steps)
        activity = [[sigmoid(drive[r][c] - 0.5) for c in range(n)] for r in range(n)]
        for _step in range(3):
            new_act = [[0.0] * n for _ in range(n)]
            for r in range(n):
                for c in range(n):
                    nb_mean = mean(activity[nr][nc] for nr, nc in neighbors4(r, c, n))
                    if mode == "cathodic_protection":
                        coupling = -2.2 * nb_mean
                    elif mode == "local_spreading":
                        coupling = +1.8 * nb_mean
                    else:
                        coupling = 0.0
                    new_act[r][c] = sigmoid(drive[r][c] + coupling - 0.5)
            activity = new_act

        flat_act = [activity[r][c] for r in range(n) for c in range(n)]
        if prev_activity is not None:
            last_persistence = pearson(prev_activity, flat_act)
        prev_activity = flat_act

        # Dry phase: corrosion accumulates and oxide partially persists
        for r in range(n):
            for c in range(n):
                cumulative[r][c] += activity[r][c]
                if mode == "memoryless":
                    oxide[r][c] = 0.0
                else:
                    oxide[r][c] = min(2.5, 0.75 * oxide[r][c] + 0.55 * activity[r][c])

    flat_cum = [cumulative[r][c] for r in range(n) for c in range(n)]
    top10_count = max(1, len(flat_cum) // 10)
    top10_share = sum(sorted(flat_cum, reverse=True)[:top10_count]) / sum(flat_cum)

    return {
        "mode": mode,
        "gini": gini(flat_cum),
        "morans_i": morans_i(cumulative),
        "top10_share": top10_share,
        "persistence_29_30": last_persistence,
        "min_cum": min(flat_cum),
        "max_cum": max(flat_cum),
    }


def main():
    print(f"{'mode':<22} {'gini':>7} {'moran_I':>9} {'top10%':>8} {'persist':>9} {'min..max':>15}")
    print("-" * 76)
    for mode in ("memoryless", "cathodic_protection", "local_spreading"):
        res = run_mode(mode)
        print(
            f"{res['mode']:<22} "
            f"{res['gini']:>7.3f} "
            f"{res['morans_i']:>9.3f} "
            f"{res['top10_share']:>7.1%} "
            f"{res['persistence_29_30']:>9.3f} "
            f"{res['min_cum']:>6.1f}..{res['max_cum']:<6.1f}"
        )


if __name__ == "__main__":
    main()
