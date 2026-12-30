# Experiment 003 — Notes & Results

Sweep: oxide retention x budget (mean activity 0.25) x coupling, 20x20, 30 cycles, seed 42. Persistence = mean cycle-to-cycle Pearson r over the last 10 cycles.

```
kind        budget   ret    gini   moran  persist
inhibition   False  0.00   0.045  -0.250    0.252
inhibition   False  0.50   0.064  -0.391    0.343
inhibition   False  0.75   0.213  -0.780    0.930
inhibition   False  0.90   0.066  -0.540    0.351
inhibition   False  0.97   0.040  -0.528    0.022
inhibition    True  0.00   0.045  -0.208    0.229
inhibition    True  0.50   0.059  -0.271    0.271
inhibition    True  0.75   0.134  -0.487    0.569
inhibition    True  0.90   0.356  -0.505    0.954
inhibition    True  0.97   0.350  -0.563    0.878
spreading    False  0.00   0.008   0.187    0.151
spreading    False  0.50   0.004   0.164    0.071
spreading    False  0.75   0.003   0.197    0.027
spreading    False  0.90   0.003   0.202    0.021
spreading    False  0.97   0.003   0.205    0.021
spreading     True  0.00   0.046   0.228    0.240
spreading     True  0.50   0.059   0.295    0.292
spreading     True  0.75   0.132   0.567    0.617
spreading     True  0.90   0.344   0.626    0.961
spreading     True  0.97   0.333   0.553    0.872

Spearman(persist, gini) = 0.973
```

## What I learned

- Lock-in explains inequality almost completely (rank correlation 0.973). Every run with Gini > 0.20 had persistence >= 0.87.
- Without a budget, more retention is *not* more memory. Inhibition peaks at retention 0.75 and collapses at 0.9 and 0.97 (persistence 0.35, then 0.02): the oxide hits its cap everywhere and the pattern dissolves. Exp 001's checkerboard was a lucky middle setting, not a general result.
- With a budget, high retention gives the strongest lock-in of all (Gini ~0.35 for both couplings). Yesterday I read the budget as the thing that causes turnover. That was only true at retention 0.75. The budget is what keeps strong retention from saturating.

Revised claim: a lasting record needs two things together, strong retention and a limit on how much can be active at once. Either one alone washes out.

## Correction (Dec 30, 2026)

The revised claim above does not hold up. I rechecked inhibition without a budget at retention 0.9 on seeds 1, 2, 3 and 42:

| oxide clip | persistence | Gini |
|---|---|---|
| 2.5 (as in the sweep) | 0.173, 0.088, 0.110, 0.351 | 0.066, 0.052, 0.062, 0.066 |
| removed | 0.923, 0.887, 0.897, 0.951 | 0.075, 0.059, 0.071, 0.076 |

- The collapse at high retention came from the arbitrary clip at 2.5. At retention 0.9 a half-active cell would settle at 2.75, so most cells pile up against the clip. Without it the pattern stays put with no budget at all.
- Persistence near 0.9 with Gini near 0.07 breaks the claim that lock-in explains inequality. The 0.973 rank correlation held only inside that one sweep.
- The original sweep used a single seed, and seed 42 turned out to be the outlier of these four.

This is a toy model. I'm closing the line here rather than adding more parameters to it.
