# Experiment 001 — Notes & Results

Run: `python3 sim.py` (20x20 grid, 30 cycles, seed=42)

```
mode                      gini   moran_I   top10%   persist        min..max
----------------------------------------------------------------------------
memoryless               0.028     0.023   10.9%     0.139    9.5..13.3
cathodic_protection      0.213    -0.780   15.8%     0.956    4.4..23.9
local_spreading          0.003     0.197   10.1%     0.126   28.6..29.5
```

## What surprised me

1. **Positive feedback without a budget causes amnesia by saturation.**
   In `local_spreading`, I expected smooth contiguous rust patches (high Moran's I, high persistence). Instead, positive neighbor coupling + persistent oxide drove nearly every cell to sigmoid saturation (`28.6..29.5` out of 30). Once everything is saturated, spatial contrast disappears (Gini `0.003`) and cycle-to-cycle correlation collapses (`0.126`) because only micro-noise remains.

2. **Inhibitory coupling (`cathodic_protection`) creates a locked checkerboard, not sparse pitting.**
   Moran's I dropped to `-0.780` and cycle-to-cycle persistence locked in at `0.956`—strong spatial memory. But Gini stayed moderate (`0.213`) because 4-neighbor inhibition splits the lattice roughly 50/50 into persistent anodes and protected cathodes rather than concentrating corrosion in a tiny minority of pits.

## Next question to test
If we add a **global or local current/resource conservation constraint** (e.g., total anodic current per wet cycle is capped, or longer-range cathodic protection beyond 1-hop neighbors), does `local_spreading` finally form persistent contiguous patches, and does `cathodic_protection` shift from checkerboard (50% active) to sparse pitting (Gini > 0.40)?
