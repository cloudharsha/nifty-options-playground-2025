# VIX Playbook

`build_vix_playbook.py` reads existing strategy results (no re-simulation), buckets every trade by the prior-session India VIX close, and backtests a VIX-switched combined book. It writes:

- `backtesting/results/vix-playbook/` — summary and day-wise CSVs
- `backtesting/site/vix-playbook/data.js` — data for the static site

```bash
python backtesting/python/vix-playbook/build_vix_playbook.py
python -m http.server 8000 -d backtesting
# open http://localhost:8000/site/vix-playbook/
```

Each source file's traded rows are reconciled to the total in its summary; the script stops if one does not match.
