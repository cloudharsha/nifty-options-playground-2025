# ATM put pricing calibration on NIFTY (2020–2026)

- 2,248 day × expiry observations: ATM put at 15:00, IV backed out with Black-Scholes (r = 0.065).
- RV20 = 20-day close-to-close vol from prior sessions only (known before the day).
- Ratio = IV / RV20. Used to price stock puts as BS(IV = ratio × stock RV20).

| Days to expiry | n | Median IV | Median RV20 | Median IV/RV20 | IQR of ratio | Median ATM put, % of spot |
|---|---:|---:|---:|---:|---|---:|
| 3–7 | 718 | 13.9% | 12.1% | 1.14 | 0.97–1.36 | 0.59% |
| 8–15 | 418 | 12.3% | 10.5% | 1.11 | 0.95–1.29 | 0.76% |
| 16–30 | 681 | 12.6% | 10.6% | 1.16 | 0.97–1.31 | 1.06% |
| 31–45 | 253 | 13.0% | 11.0% | 1.19 | 0.99–1.35 | 1.28% |
| 46–60 | 178 | 13.0% | 10.9% | 1.20 | 1.04–1.31 | 1.56% |

## By year (all expiries 3–60 days)

| Year | n | Median IV/RV20 |
|---|---:|---:|
| 2020 | 95 | 1.24 |
| 2021 | 95 | 1.22 |
| 2022 | 99 | 1.12 |
| 2023 | 96 | 1.18 |
| 2024 | 166 | 1.03 |
| 2025 | 1,233 | 1.16 |
| 2026 | 464 | 1.14 |

Overall median IV/RV20 (8–60 days): **1.15**.
