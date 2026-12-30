# Experiment 004 — Forecasting daily global earthquake counts

Run: `python3 backtest.py counts.csv`. It downloads USGS worldwide M>=4.5 earthquakes for 2021-2025 on the first run. Each day in 2022-2025 is forecast from earlier days only.

1461 days, mean 20.78 per day, variance/mean 11.74, busiest day 422 (2025-07-30).

Mean absolute error:

| period | 10-day mean | 365-day mean | 30-day mean | 50/50 blend of 10d and 365d |
|---|---|---|---|---|
| 2022 | 6.105 | 6.354 | 6.071 | 6.018 |
| 2023 | 7.542 | 7.513 | 7.637 | 7.032 |
| 2024 | 4.970 | 5.717 | 4.817 | 5.100 |
| 2025 | 8.995 | 8.498 | 9.357 | 8.053 |
| all | 6.902 | 7.020 | 6.969 | 6.550 |

The 10-day mean beats the 365-day mean by under 2% overall and in only two of four years, though it is closer on 56.7% of days. The 30-day mean and the blend were exploratory comparisons chosen before the run but without a prediction. The blend's lead needs checking on held-out data, such as 2026.
