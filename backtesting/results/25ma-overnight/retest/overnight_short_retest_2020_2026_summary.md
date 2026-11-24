# 25-SMA Overnight Short — Retest With Direction Controls (2020-2026)

- Matched nights (both sides tradable at every offset): `1142` (2020-01-20 to 2026-06-15)
- Dropped: `{'no_signal': 8, 'pre_options': 245, 'missing_contract_or_bar': 455}`
- Costs: Rs 25/order, 1.0 pt/order slippage; capital Rs 10L, CAGR over the traded span
- Random control: 1000 seeds, coin-flip side per night

| Offset | Signal net | Signal CAGR | Signal DD | Inverted net | Always PE | Always CE | Random median | Signal pctile vs random |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ITM_300 | 1,339,396 | 14.20% | 394,855 | -2,236,452 | 539,362 | -1,436,419 | -423,634 | 98.0 |
| ITM_200 | 1,332,598 | 14.15% | 353,561 | -1,978,090 | 601,862 | -1,247,355 | -292,958 | 98.0 |
| ITM_100 | 1,237,961 | 13.41% | 314,282 | -1,693,719 | 570,911 | -1,026,668 | -205,653 | 98.1 |
| ATM_0 | 1,015,110 | 11.57% | 263,384 | -1,329,562 | 454,380 | -768,832 | -139,455 | 98.1 |
| OTM_100 | 749,993 | 9.14% | 220,178 | -1,105,418 | 246,262 | -601,687 | -177,605 | 98.3 |

Spot hit rate of the signal on the overnight move: 52.5% over 1142 nights.

