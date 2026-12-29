# Experiment 002 — Notes & Results

Run: `python3 sim.py` (20x20, 30 cycles, seed=42, budget = mean activity 0.25 via a global threshold offset)

```
mode                      gini   moran_I   top10%   persist        min..max
----------------------------------------------------------------------------
spreading+budget         0.132     0.567   15.5%     0.674    4.4..19.7
inhibition+budget        0.134    -0.487   15.1%     0.635    3.8..16.8
inhibition_r2            0.110    -0.162   13.3%     0.756    6.9..21.0
inhibition_r2+budget     0.097    -0.109   13.6%     0.474    4.6..14.3
none+budget              0.089     0.018   13.2%     0.434    4.6..14.3
```

## What I learned

- The budget rescued *spatial* structure for spreading (Moran's I 0.197 -> 0.567: real contiguous patches) but not *inequality* (Gini only 0.132).
- I expected a budget to sharpen pits. It did the opposite for inhibition: Gini fell from 0.213 to 0.134, and lock-in fell from 0.956 to 0.635.
- Radius-2 inhibition also lowered Gini instead of raising it.

The pattern across both experiments: **cumulative inequality is not set by how sparse the pattern is in any one cycle; it is set by how long the pattern stays in the same place.** Exp 001's checkerboard was 50/50 but almost perfectly locked (0.956), so it accumulated more contrast than any sparser, wandering pattern here. Sparse patches that drift average themselves out.

So "memory" in the integrated record = spatial pattern x temporal lock-in. A budget creates competition, competition creates turnover, and turnover erases the record.

## Next question
Is there a trade-off curve? Sweep oxide retention (0.75 now) against budget and plot Gini vs persistence. Prediction: Gini rises steeply only once persistence > ~0.9.
