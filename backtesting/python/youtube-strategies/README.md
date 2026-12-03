# YouTube strategies

Strategies taken from YouTube videos, rules extracted from transcript and on-screen frames
(see the `youtube-strategy-backtest` skill), each tested as stated first and then with a few
labelled variants. One section per video in
[`docs/results/youtube-strategies.md`](../../docs/results/youtube-strategies.md).

| Runner | Video | What it tests |
|---|---|---|
| [`run_prsundar_long_dated_ratios.py`](run_prsundar_long_dated_ratios.py) | [P R Sundar, "Some OPTIONS Strategies"](https://www.youtube.com/watch?v=UUeXEgZIykk) | 1x2x2x2 NIFTY monthly put ladder ~70 days out; synthetic long + 2 short calls ~61 days out |
| [`stress_prsundar_ratios_spot.py`](stress_prsundar_ratios_spot.py) | same | Expiry payoff of both shapes on every 70-day NIFTY spot window since 2019 (crash exposure) |

```bash
# from the repo root
python backtesting/python/youtube-strategies/run_prsundar_long_dated_ratios.py --structure put-ratio
python backtesting/python/youtube-strategies/run_prsundar_long_dated_ratios.py --structure put-ratio --missing-leg bs
python backtesting/python/youtube-strategies/run_prsundar_long_dated_ratios.py --structure synth-call
python backtesting/python/youtube-strategies/stress_prsundar_ratios_spot.py
```

Results: [`results/youtube-strategies/`](../../results/youtube-strategies/).
