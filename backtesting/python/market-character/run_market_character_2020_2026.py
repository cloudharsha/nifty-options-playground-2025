#!/usr/bin/env python3
"""
Market character study, NIFTY (or SENSEX) 2020-2026: how have sessions behaved,
year by year and in recent months, on expiry vs non-expiry days?

No trades are simulated. Each session gets descriptive measures from the
5-minute spot file and the prior session's India VIX close:

  VIX            prior close, 20-session change; implied 1-day move = VIX/sqrt(252)
  realised/IV    |09:20 -> 15:20 move| / implied 1-day move (a short straddle over
                 that window wins on average when this is low; E|N(0,1)| = 0.80)
  range/IV       (high - low) / prior close / implied 1-day move
  trend day      |close - open| >= 70% of the day's range
  reversal day   12:00 -> 15:20 retraces >= 50% of a 09:20 -> 12:00 move of >= 0.3%
  momentum       sign agreement and correlation of 09:15->10:15 vs 10:15->15:20,
                 and of 09:15->14:30 vs 14:30->15:25
  gap            |gap| >= 0.3%: share that fill (touch prior close) and that
                 extend (close further away than the open)
  ORB 30m        first break of the 09:15-09:44 range: share closing beyond it
                 on that side
  realised vol   20-session close-to-close vol (annualised) vs VIX: the variance
                 risk premium option sellers live on

Expiry days come from the option folders of BOTH indices (a day is "expiry" if
either NIFTY or SENSEX expires). Spot bar stamped T covers T..T+5m.

Output: backtesting/results/market-character/
  market_character_<index>_daywise.csv, market_character_<index>_summary.md
"""
from __future__ import annotations

import argparse
import bisect
import csv
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean, median


def parse_args():
    root = Path(__file__).resolve().parents[3]
    p = argparse.ArgumentParser(description="Descriptive market-character study by year / recent months, expiry vs non-expiry days.")
    p.add_argument("--index", choices=["NIFTY", "SENSEX"], default="NIFTY")
    p.add_argument("--spot-file", type=Path, default=None)
    p.add_argument("--nifty-options-dir", type=Path, default=root / "NiftyOptions_2020_2026/Options")
    p.add_argument("--sensex-options-dir", type=Path, default=root / "SensexOptions_2024_2026/Options")
    p.add_argument("--vix-file", type=Path, default=root / "backtesting/data/india_vix_daily.csv")
    p.add_argument("--results-dir", type=Path, default=root / "backtesting/results/market-character")
    p.add_argument("--start-date", default="2020-01-01")
    p.add_argument("--end-date", default="2026-12-31")
    p.add_argument("--recent-months", type=int, default=9, help="'recent' window length for the half-year table")
    a = p.parse_args()
    a.spot_file = a.spot_file or root / ("nifty/NIFTY50_INDEX_5m_last_7y.csv" if a.index == "NIFTY" else "nifty/SENSEX_INDEX_5m_last_7y.csv")
    return a


def corr(x, y):
    if len(x) < 3:
        return float("nan")
    mx, my = mean(x), mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sx = math.sqrt(sum((a - mx) ** 2 for a in x))
    sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sxy / (sx * sy) if sx and sy else float("nan")


def main():
    a = parse_args()
    a.results_dir.mkdir(parents=True, exist_ok=True)

    bars = defaultdict(dict)   # date -> hm -> (o,h,l,c)
    with a.spot_file.open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            bars[r["timestamp"][:10]][r["timestamp"][11:16]] = (float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"]))
    sessions = sorted(d for d in bars if "09:15" in bars[d] and "15:20" in bars[d])

    with a.vix_file.open(newline="") as fh:
        vix = [(r["date"], float(r["close"])) for r in csv.DictReader(fh)]
    vd = [d for d, _ in vix]

    def vix_before(d, back=1):
        i = bisect.bisect_left(vd, d) - back
        return vix[i][1] if i >= 0 else None

    nifty_exp = {p.name for p in a.nifty_options_dir.iterdir() if p.is_dir()}
    sensex_exp = {p.name for p in a.sensex_options_dir.iterdir() if p.is_dir()}

    rows = []
    closes = []
    for i, d in enumerate(sessions):
        b = bars[d]
        hms = sorted(b)
        O, C = b["09:15"][0], b[hms[-1]][3]
        H, L = max(x[1] for x in b.values()), min(x[2] for x in b.values())
        closes.append(C)
        if i == 0 or not (a.start_date <= d <= a.end_date):
            continue
        pc = closes[-2]
        px = lambda hm: b[hm][0] if hm in b else None
        p920, p1015, p1200, p1430, p1520 = px("09:20"), px("10:15"), px("12:00"), px("14:30"), px("15:20")
        if None in (p920, p1015, p1200, p1430, p1520):
            continue
        v = vix_before(d)
        v20 = vix_before(d, 21)
        iv1 = v / 100 / math.sqrt(252) if v else None
        # realised 20-session close-to-close vol up to the PRIOR close
        rets = [math.log(closes[j] / closes[j - 1]) for j in range(max(1, len(closes) - 21), len(closes) - 1)]
        rv20 = math.sqrt(sum(x * x for x in rets) / len(rets) * 252) * 100 if len(rets) >= 15 else None
        gap = O / pc - 1
        am, pm = p1200 / p920 - 1, p1520 / p1200 - 1
        day = p1520 / p920 - 1
        # ORB 30m
        orb = [b[h] for h in hms if "09:15" <= h <= "09:40"]
        oh, ol = max(x[1] for x in orb), min(x[2] for x in orb)
        side = None
        for h in hms:
            if h < "09:45":
                continue
            if b[h][1] > oh and b[h][2] < ol:
                side = "both"
                break
            if b[h][1] > oh:
                side = "up"
                break
            if b[h][2] < ol:
                side = "down"
                break
        orb_follow = None if side in (None, "both") else ((C > oh) if side == "up" else (C < ol))
        gap_fill = gap_ext = None
        if abs(gap) >= 0.003:
            gap_fill = (L <= pc) if gap > 0 else (H >= pc)
            gap_ext = (C > O) if gap > 0 else (C < O)
        rows.append(dict(
            date=d, year=d[:4], weekday=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][__import__("datetime").date.fromisoformat(d).weekday()],
            nifty_expiry=int(d in nifty_exp), sensex_expiry=int(d in sensex_exp),
            expiry=int(d in nifty_exp or (d in sensex_exp and d >= "2024-10-01")),
            prior_vix=v, vix_chg20=(v - v20) if v and v20 else None, rv20=rv20,
            vrp=(v - rv20) if v and rv20 else None,
            gap_pct=gap * 100, range_pct=(H - L) / pc * 100, day_move_pct=day * 100,
            realised_iv=abs(day) / iv1 if iv1 else None, range_iv=(H - L) / pc / iv1 if iv1 else None,
            trend_day=int(H > L and abs(C - O) >= 0.7 * (H - L)),
            reversal_day=int(abs(am) >= 0.003 and pm * am < 0 and abs(pm) >= 0.5 * abs(am)),
            big_am=int(abs(am) >= 0.003),
            r_first_hour=(p1015 / O - 1) * 100, r_rest=(p1520 / p1015 - 1) * 100,
            r_to_1430=(p1430 / O - 1) * 100, r_last_hour=(C / p1430 - 1) * 100,
            gap_fill=gap_fill, gap_extend=gap_ext, orb_side=side, orb_follow=orb_follow,
            close_loc=(C - L) / (H - L) if H > L else 0.5,
        ))

    with (a.results_dir / f"market_character_{a.index.lower()}_daywise.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})

    write_summary(a, rows, vix)
    print(f"{a.index}: {len(rows)} sessions -> {a.results_dir}")


def profile(rs):
    """One row of descriptive numbers for a set of sessions."""
    if not rs:
        return None
    f = lambda k: [r[k] for r in rs if r[k] is not None]
    pct = lambda k: 100 * mean(r[k] for r in rs)
    gaps = [r for r in rs if r["gap_fill"] is not None]
    orbs = [r for r in rs if r["orb_follow"] is not None]
    fh, rest = f("r_first_hour"), f("r_rest")
    to14, last = f("r_to_1430"), f("r_last_hour")
    big = [r for r in rs if r["big_am"]]
    return dict(
        n=len(rs), vix=mean(f("prior_vix")) if f("prior_vix") else float("nan"),
        rv=mean(f("rv20")) if f("rv20") else float("nan"), vrp=mean(f("vrp")) if f("vrp") else float("nan"),
        range=median(f("range_pct")), absmove=median([abs(x) for x in f("day_move_pct")]),
        riv=mean(f("realised_iv")) if f("realised_iv") else float("nan"),
        rangeiv=mean(f("range_iv")) if f("range_iv") else float("nan"),
        over1=100 * mean(x > 1.0 for x in f("realised_iv")) if f("realised_iv") else float("nan"),
        trend=pct("trend_day"), rev=100 * mean(r["reversal_day"] for r in big) if big else float("nan"),
        mom_agree=100 * mean((x > 0) == (y > 0) for x, y in zip(fh, rest)), mom_corr=corr(fh, rest),
        last_corr=corr(to14, last),
        gap_n=len(gaps), gap_fill=100 * mean(r["gap_fill"] for r in gaps) if gaps else float("nan"),
        gap_ext=100 * mean(r["gap_extend"] for r in gaps) if gaps else float("nan"),
        gap_corr=corr([r["gap_pct"] for r in rs], [r["day_move_pct"] for r in rs]),
        orb=100 * mean(r["orb_follow"] for r in orbs) if orbs else float("nan"),
    )


HDR = ("| {k} | n | VIX | RV20 | VIX−RV | Med range % | Med abs 09:20→15:20 % | Realised/IV | Days > IV | Trend days | "
       "Reversals* | 1st-hr agree | 1st-hr corr | Last-hr corr | Gap fill | Gap extend | ORB follow |")
SEP = "|---|" + "---:|" * 16


def fmt(k, p):
    return (f"| {k} | {p['n']} | {p['vix']:.1f} | {p['rv']:.1f} | {p['vrp']:+.1f} | {p['range']:.2f} | {p['absmove']:.2f} | "
            f"{p['riv']:.2f} | {p['over1']:.0f}% | {p['trend']:.0f}% | {p['rev']:.0f}% | {p['mom_agree']:.0f}% | "
            f"{p['mom_corr']:+.2f} | {p['last_corr']:+.2f} | {p['gap_fill']:.0f}% | {p['gap_ext']:.0f}% | {p['orb']:.0f}% |")


def half(d):
    return f"{d[:4]}-H{1 if d[5:7] <= '06' else 2}"


def write_summary(a, rows, vix):
    non = [r for r in rows if not r["expiry"]]
    exp = [r for r in rows if r["expiry"]]
    last_day = rows[-1]["date"]
    y, m = int(last_day[:4]), int(last_day[5:7]) - a.recent_months
    while m <= 0:
        y, m = y - 1, m + 12
    recent_start = f"{y}-{m:02d}-01"
    L = [f"# Market character — {a.index} {rows[0]['date']} to {last_day}", "",
         "Generated by `backtesting/python/market-character/run_market_character_2020_2026.py`. Descriptive only — no trades.", "",
         "## How to read the columns", "",
         "- **VIX** = prior-session India VIX close. **RV20** = 20-session realised close-to-close vol (annualised %), up to the prior close. "
         "**VIX−RV** = the volatility risk premium: positive means options priced richer than the market has been moving.",
         "- **Realised/IV** = |09:20 → 15:20 move| ÷ VIX-implied 1-day move. A random-walk day averages ~0.80. Lower is better for a short straddle. "
         "**Days > IV** = share of days that moved more than one implied day.",
         "- **Trend days**: close − open ≥ 70% of the day's range. **Reversals***: of days with a ≥0.3% 09:20→12:00 move, "
         "the share where 12:00→15:20 gave back at least half of it.",
         "- **1st-hr agree / corr**: does 09:15→10:15 predict 10:15→15:20? 50% / 0 = no. Above = momentum, below = mean reversion. "
         "**Last-hr corr**: 09:15→14:30 vs 14:30→close.",
         "- **Gap fill / extend**: of |gap| ≥ 0.3% days, share that touched the prior close / closed further from it than the open. "
         "**ORB follow**: first break of the 30-minute range closes beyond it on that side.",
         "- Expiry = NIFTY or SENSEX weekly expiry (SENSEX from Oct 2024).", ""]

    L += ["## Non-expiry days by year", "", HDR.format(k="Year"), SEP]
    for yr in sorted({r["year"] for r in non}):
        L.append(fmt(yr, profile([r for r in non if r["year"] == yr])))
    L += ["", "## Expiry days by year", "", HDR.format(k="Year"), SEP]
    for yr in sorted({r["year"] for r in exp}):
        L.append(fmt(yr, profile([r for r in exp if r["year"] == yr])))

    L += ["", "## Non-expiry days by half-year (2023 on)", "", HDR.format(k="Half"), SEP]
    for h in sorted({half(r["date"]) for r in non if r["date"] >= "2023-01-01"}):
        L.append(fmt(h, profile([r for r in non if half(r["date"]) == h])))

    L += ["", f"## Recent ({recent_start} on) vs 2020–2024, non-expiry days by weekday", "", HDR.format(k="Window / day"), SEP]
    for lab, sel in (("2020–2024", lambda r: r["date"] < "2025-01-01"), ("2025", lambda r: r["year"] == "2025"),
                     (f"recent", lambda r: r["date"] >= recent_start)):
        L.append(fmt(f"**{lab} all**", profile([r for r in non if sel(r)])))
        for wd in ("Mon", "Tue", "Wed", "Thu", "Fri"):
            p = profile([r for r in non if sel(r) and r["weekday"] == wd])
            if p and p["n"] >= 10:
                L.append(fmt(f"{lab} {wd}", p))

    # VIX path, monthly, last 24 months of VIX data
    mon = defaultdict(list)
    for d, c in vix:
        mon[d[:7]].append(c)
    keys = sorted(mon)[-24:]
    L += ["", "## India VIX — monthly average and range (last 24 months of VIX data)", "",
          "| Month | Avg | Min | Max | Yearly avg for context |", "|---|---:|---:|---:|---:|"]
    yavg = defaultdict(list)
    for d, c in vix:
        yavg[d[:4]].append(c)
    for k in keys:
        L.append(f"| {k} | {mean(mon[k]):.2f} | {min(mon[k]):.2f} | {max(mon[k]):.2f} | {mean(yavg[k[:4]]):.2f} |")
    L += ["", "| Year | VIX avg | VIX min | VIX max | Days < 12 | Days > 20 |", "|---|---:|---:|---:|---:|---:|"]
    for yr in sorted(yavg):
        if yr < "2020":
            continue
        v = yavg[yr]
        L.append(f"| {yr} | {mean(v):.2f} | {min(v):.2f} | {max(v):.2f} | {sum(x < 12 for x in v)} | {sum(x > 20 for x in v)} |")

    # conditional: what predicts a quiet non-expiry day?
    L += ["", "## Non-expiry days: what came before a quiet day? (realised/IV by condition, all years)", "",
          "| Condition | n | Realised/IV | Days > IV | Trend days | Reversals* |", "|---|---:|---:|---:|---:|---:|"]
    conds = [
        ("VIX − RV20 > +3 (options rich)", lambda r: r["vrp"] is not None and r["vrp"] > 3),
        ("VIX − RV20 between −1 and +3", lambda r: r["vrp"] is not None and -1 <= r["vrp"] <= 3),
        ("VIX − RV20 < −1 (options cheap)", lambda r: r["vrp"] is not None and r["vrp"] < -1),
        ("VIX rose > 2 pts over 20 sessions", lambda r: r["vix_chg20"] is not None and r["vix_chg20"] > 2),
        ("VIX fell > 2 pts over 20 sessions", lambda r: r["vix_chg20"] is not None and r["vix_chg20"] < -2),
        ("|gap| < 0.2%", lambda r: abs(r["gap_pct"]) < 0.2),
        ("|gap| ≥ 0.5%", lambda r: abs(r["gap_pct"]) >= 0.5),
        ("Prior VIX < 12", lambda r: r["prior_vix"] is not None and r["prior_vix"] < 12),
        ("Prior VIX 12–16", lambda r: r["prior_vix"] is not None and 12 <= r["prior_vix"] < 16),
        ("Prior VIX ≥ 16", lambda r: r["prior_vix"] is not None and r["prior_vix"] >= 16),
    ]
    for name, fn in conds:
        rs = [r for r in non if fn(r)]
        p = profile(rs)
        if p:
            L.append(f"| {name} | {p['n']} | {p['riv']:.2f} | {p['over1']:.0f}% | {p['trend']:.0f}% | {p['rev']:.0f}% |")
    L.append("")
    (a.results_dir / f"market_character_{a.index.lower()}_summary.md").write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    main()
