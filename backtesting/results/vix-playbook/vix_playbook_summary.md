# VIX Playbook - strategies by India VIX band, and a VIX-switched portfolio

Generated 2026-11-26 by `backtesting/python/vix-playbook/build_vix_playbook.py` from existing result CSVs. Browse it as a site: `python -m http.server 8000 -d backtesting`, then open http://localhost:8000/site/vix-playbook/.

## Method

- Band = India VIX close of the session before entry (no lookahead).
- Metric = net P/L per share in basis points of the prior-session NIFTY close (removes lot-size eras and index level).
- A band is ON for a strategy when it has >= 15 trades there, mean > 0 and t-stat >= 1.0.
- Walk-forward: rules for year Y use trades before Y only; test years 2021-2026.
- Portfolio capital base Rs 3,003,950 (intraday slot at the expiry-day straddle's peak margin + weekly + 25-SMA + Supertrend bases).

## Strategy x band, mean bps per share (ON bands marked *)

| Strategy | <12 | 12-14 | 14-16 | 16-18 | 18-20 | 20-24 | 24+ | Net P/L |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Daily Adjusted Straddle | +0.2 (251) | -1.3 (327) | +3.5* (271) | +4.3* (167) | +1.7 (167) | +3.1* (240) | +4.7 (158) | Rs 1,580,455 |
| Intraday Straddle, 50% Stop | +0.4 (251) | -0.5 (325) | +0.6 (270) | +3.6* (165) | +2.4* (165) | +4.1* (239) | +10.0* (156) | Rs 1,557,357 |
| Expiry-Day Straddle | +0.8 (55) | +0.8 (63) | +7.4* (59) | +6.4* (35) | +6.8* (35) | +6.7* (51) | +10.0* (32) | Rs 894,850 |
| Expiry-Day Strangle +/-100 | +0.2 (55) | +0.9 (63) | +4.6* (59) | +1.6 (35) | +1.0 (35) | +5.2* (51) | +9.3* (32) | Rs 517,802 |
| Weekly Adjusted Straddle | +6.9* (55) | +4.1 (74) | +21.0* (56) | +21.8* (32) | +23.9* (33) | +40.5* (48) | +64.1* (30) | Rs 793,240 |
| 25-SMA Overnight Short, ITM 200 | +2.1* (218) | +2.8* (280) | -0.4 (218) | +3.3 (134) | +3.1 (134) | +2.6 (180) | +11.3* (106) | Rs 1,824,282 |
| Supertrend Synthetic Future | +8.6* (164) | +9.0* (228) | -3.1 (205) | +3.8 (120) | +6.1 (128) | +1.0 (162) | +21.8 (118) | Rs 771,407 |
| Human-Compatible 25-SMA Intraday | +0.9 (214) | -0.7 (290) | -1.1 (247) | -1.2 (155) | +0.7 (157) | -2.3 (227) | +0.7 (150) | Rs -341,725 |
| 25-SMA Intraday Trailing | -0.9 (251) | -2.1 (327) | -2.3 (270) | -4.0 (167) | -2.3 (166) | -1.4 (240) | +6.1* (155) | Rs -1,415,087 |
| Expiry-Day Iron Condor | -0.1 (55) | -0.0 (63) | -0.1 (59) | -0.1 (35) | -0.0 (35) | -0.1 (50) | -0.1 (30) | Rs -2,225,574 |
| Intraday Iron Condor | -17.5 (246) | -29.9 (272) | -18.4 (205) | -14.9 (84) | -20.6 (79) | -31.1 (71) | -43.5 (15) | Rs -2,287,218 |
| Short Strangle 800 | -1.3 (248) | -1.5 (319) | -1.5 (258) | -1.4 (160) | -2.0 (158) | -1.6 (232) | -1.8 (147) | Rs -241,311 |
| Call Ladder 1x3x2 | -0.7 (53) | -1.7 (73) | -2.6 (53) | -1.4 (32) | -2.3 (32) | -1.3 (48) | -5.3 (28) | Rs -73,547 |
| Expiry-Day Adjusting Strangle | -11.0 (55) | -10.1 (63) | -11.5 (58) | -12.3 (35) | -12.8 (35) | -15.3 (50) | -13.7 (30) | Rs -394,409 |

## Portfolio

| Variant | Period | Net P/L | CAGR | Max DD | Win days |
|---|---|---:|---:|---:|---:|
| Always on (no VIX gate) | 2020-01-01 - 2026-06-16 | Rs 4,974,458 | 16.34% | Rs 492,940 | 59.7% |
| Evidence rule, in-sample | 2020-01-01 - 2026-06-16 | Rs 4,424,025 | 15.05% | Rs 255,005 | 62.1% |
| Veto rule, in-sample | 2020-01-01 - 2026-06-16 | Rs 4,976,976 | 16.34% | Rs 340,287 | 59.7% |
| Always on | 2021-01-01 - 2026-06-16 | Rs 4,055,241 | 16.96% | Rs 492,940 | 59.5% |
| Evidence rule, in-sample | 2021-01-01 - 2026-06-16 | Rs 3,655,032 | 15.72% | Rs 255,005 | 61.2% |
| Veto rule, in-sample | 2021-01-01 - 2026-06-16 | Rs 4,038,531 | 16.91% | Rs 340,287 | 59.0% |
| Evidence rule, walk-forward | 2021-01-01 - 2026-06-16 | Rs 1,666,858 | 8.43% | Rs 309,134 | 55.8% |
| Veto rule, walk-forward | 2021-01-01 - 2026-06-16 | Rs 3,807,025 | 16.19% | Rs 382,100 | 59.7% |

## Caveats

- Bands were inspected before the rule was fixed; only the walk-forward row is free of that hindsight.
- Cost models differ by strategy (flat Rs 25 vs full statutory); fills are at recorded prices, optimistic on gap days.
- 351 of 392 days with VIX >= 20 are 2020-22; recent spikes (2024-26) behaved differently.
- Capital bases are references, not SPAN margin; the daily adjusted straddle's Rs 3L base understates real margin.
