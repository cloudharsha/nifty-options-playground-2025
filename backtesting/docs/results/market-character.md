# Market Character

A descriptive study: how have sessions behaved, and has that changed recently?
NIFTY and SENSEX spot (5-minute), Jan 2020 to 19 Jun 2026, plus India VIX to
Sep 2026. Expiry days of either index are kept apart from other days. No trades
are simulated, so there are no costs or capital base.

- Script: [`backtesting/python/market-character/`](../../python/market-character/)
- Results: [NIFTY](../../results/market-character/market_character_nifty_summary.md),
  [SENSEX](../../results/market-character/market_character_sensex_summary.md)

Back to the [backtesting index](../../README.md).

## Findings (non-expiry days)

| Measure | 2020–2024 | 2025 | Sep 2025 – Jun 2026 |
|---|---:|---:|---:|
| Prior VIX, average | 18.2 | 13.3 | 14.6 |
| VIX − 20-day realised vol (option richness) | +2.4 | +2.3 | +1.3 (2026-H1: +0.2) |
| Realised 09:20→15:20 move ÷ VIX-implied day | 0.51 | 0.50 | 0.54 |
| Gaps ≥0.3% that fill | 44% | 34% | 28% (2026: 23%) |
| Last-hour follow-through (corr of 09:15→14:30 vs 14:30→close) | +0.07 | +0.15 | +0.26 |
| Trend days (close−open ≥70% of range) | 24% | 27% | 25% |
| Midday reversals | 25% | 15% | 28% |

NIFTY figures; SENSEX matches closely, which is expected because the two
indices move almost together.

- **VIX is not trending up.** It hit record lows in late 2025 (Dec avg 10.2),
  spiked in Mar–Apr 2026 (peak 27.9), and is back near 11 by Aug–Sep 2026.
- **Options got cheaper relative to realised moves in 2026-H1.** VIX − RV fell
  to about zero from a steady +2 to +3. That is bad for premium selling.
- **Gaps fill less and less.** Gap fills fell from 44% to 23–28%, so gaps now
  tend to keep going rather than fill. This matches the gap-fade failure in
  [directional-intraday](directional-intraday.md).
- **Late-day follow-through has grown.** On non-expiry days where 09:15→14:30
  moved at least 0.6%, following that direction to the close made +5.7 bps
  gross (NIFTY, t 2.7). It made nothing or lost in 2023–2024. By prior VIX it is
  negative below 16 and +7 to +11 bps at 16 and above. That is a high-VIX
  effect, and most such days fall in 2020–22. Futures costs are about 3 bps,
  which leaves +2 to +3 bps net at best.
- **Nothing reliably predicts a quiet day.** Realised/IV stays near 0.5 under
  every condition tested. A falling VIX (0.45) and VIX < 12 (7% of days beat IV)
  are the quietest, but premium is smallest there.
