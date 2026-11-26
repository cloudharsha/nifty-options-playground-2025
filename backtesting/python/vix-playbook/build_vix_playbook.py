#!/usr/bin/env python3
"""Build the VIX playbook: per-strategy results by India VIX band, and a
VIX-switched combined portfolio, from result CSVs that already exist.

Nothing here re-simulates option fills. Every number comes from a strategy's
own trade/day file under backtesting/results/, filtered to traded rows and
reconciled against the total its summary reports.

Causality
---------
* The VIX band for a trade is the India VIX close of the session BEFORE the
  entry date. The entry day's own close is not knowable at 09:20.
* Walk-forward rules for year Y are fitted on trades whose entry date is before
  1 Jan Y only. 2020 is training-only, so walk-forward results start 2021.
* Positions are never force-closed when the band changes; the gate applies to
  new entries only (a weekly cycle or a Supertrend holding runs to its own exit).

Normalisation
-------------
Strategy P/L is compared across years as net rupees per share in basis points
of the prior-session NIFTY close, which removes the lot-size eras (75/50/25/75/65)
and the 2020 -> 2026 rise in index level.

Outputs
-------
results/vix-playbook/vix_playbook_summary.md
results/vix-playbook/vix_playbook_<variant>_daywise.csv
site/vix-playbook/data.js   (window.PLAYBOOK = {...}, read by the static site)

Usage (from the repo root):
    python backtesting/python/vix-playbook/build_vix_playbook.py
    python -m http.server 8000 -d backtesting
    # open http://localhost:8000/site/vix-playbook/
"""
from __future__ import annotations

import argparse
import bisect
import csv
import json
import math
from collections import defaultdict
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
BT = REPO / "backtesting"
RES = BT / "results"

BANDS = [(0, 12), (12, 14), (14, 16), (16, 18), (18, 20), (20, 24), (24, 999)]
BAND_NAMES = ["<12", "12-14", "14-16", "16-18", "18-20", "20-24", "24+"]
MIN_N = 15          # fewer trades than this in a band -> no evidence -> OFF
MIN_T = 1.0         # band switches ON when mean > 0 and t-stat >= this
WF_START = 2021     # first walk-forward test year (2020 is training only)

LOT_ERAS = [("2021-10-06", 75), ("2024-04-25", 50), ("2024-11-21", 25), ("2025-12-30", 75), ("9999-12-31", 65)]

# --------------------------------------------------------------------------
# Strategy registry. `expected` is the net P/L the strategy's own summary
# reports; the loader refuses to continue if the file does not reconcile.
# --------------------------------------------------------------------------
STRATS = [
    dict(id="adj_daily", name="Daily Adjusted Straddle", short="Adj. straddle (daily)",
         family="adjusted-straddle", role="candidate", slot="intraday",
         file="adjusted-straddle-half-add/adjusted_straddle_half_add_2020_2026_intraday_otm_srch5_fb_cap3_0dte_q300_stat_slip0.2_brk20_cycles.csv",
         summary="adjusted-straddle-half-add/adjusted_straddle_half_add_2020_2026_intraday_otm_srch5_fb_cap3_0dte_q300_stat_slip0.2_brk20_summary.md",
         qty_fixed=300, exit="same", capital=300000, expected=1580455.30,
         what="Sells a 300-qty NIFTY ATM straddle at 09:20 every session and closes it at 15:20. When one side decays to half the other it sells more of the weak side further OTM (max 3 legs a side, then rolls), and buys legs back as the market returns to parity. On expiry day it trades the expiring contract (0 DTE).",
         rules=["Entry 09:20, ATM straddle, 300 qty; up to +/-5 strikes searched for a CE/PE pair within 20%, best pair taken if none qualifies",
                "Add: weak side <= 50% of strong side -> sell a further-OTM leg sized ~25% of the strong side",
                "Cap 3 legs per side; at the cap roll the cheapest weak leg so the weak side is ~75% of the strong side",
                "Unwind one stacked leg each time the single side is back to parity",
                "Exit everything 15:20. No stop loss, no target",
                "Costs: Rs 20/order + full statutory charges + 0.2 pt slippage per order"]),
    dict(id="straddle50", name="Intraday Straddle, 50% Stop", short="Straddle 50% SL",
         family="intraday-straddle", role="candidate", slot="intraday",
         file="intraday-straddle/intraday_atm_straddle_expiry_incl_nifty_sl50_daywise.csv",
         summary="intraday-straddle/intraday_atm_straddle_expiry_incl_nifty_sl50_summary.md",
         qty_col="quantity", exit="same", capital=1000000, expected=1557357.03,
         what="Sells a ~300-qty NIFTY ATM straddle at 09:20 every session, current weekly expiry (expiry day included). Each leg has its own stop at 50% above its entry price; whatever survives is closed at 15:20.",
         rules=["Entry 09:20, sell ATM CE + PE, ~300 qty (lot-size aware)",
                "Independent stop per leg at 150% of that leg's entry price",
                "Exit 15:20 if not stopped; no balance filter, no re-entry",
                "Costs: Rs 25/order + 0.5 pt slippage per order (no statutory charges)"]),
    dict(id="exp_straddle", name="Expiry-Day Straddle", short="Expiry-day straddle",
         family="expiry-day-short-premium", role="candidate", slot="intraday",
         file="expiry-day-short-premium/expiry_day_straddle_strangle_2020_2026_sl150_bal20_srch5_fb_daywise.csv",
         group=("offset", "0"),
         summary="expiry-day-short-premium/expiry_day_straddle_strangle_2020_2026_sl150_bal20_srch5_fb_summary.md",
         qty_col="qty", exit="same", capital=1106950, expected=894850.01,
         what="Trades only on weekly expiry day: sells a ~300-qty ATM straddle of the expiring contract at 09:20, with a 50% stop on each leg, and closes the rest at 15:20.",
         rules=["Expiry days only, one trade per expiry",
                "Entry 09:20, ATM straddle of the expiring contract, centre shifted up to +/-5 strikes for CE/PE balance",
                "Independent stop per leg at 150% of entry",
                "Exit 15:20; no target, no adjustment",
                "Costs: Rs 25/order + 0.5 pt slippage per order. Capital = modelled peak margin"]),
    dict(id="exp_str100", name="Expiry-Day Strangle +/-100", short="Expiry-day strangle 100",
         family="expiry-day-short-premium", role="reference", slot=None,
         file="expiry-day-short-premium/expiry_day_straddle_strangle_2020_2026_sl150_bal20_srch5_fb_daywise.csv",
         group=("offset", "100"),
         summary="expiry-day-short-premium/expiry_day_straddle_strangle_2020_2026_sl150_bal20_srch5_fb_summary.md",
         qty_col="qty", exit="same", capital=1109225, expected=517802.0,
         what="The expiry-day straddle with both legs moved 100 points out of the money. Smaller profit, much smaller drawdown. Shown for reference; it is the same trade slot as the expiry-day straddle.",
         rules=["Expiry days only; CE at centre+100, PE at centre-100",
                "Same stop, timing and costs as the expiry-day straddle"]),
    dict(id="adj_weekly", name="Weekly Adjusted Straddle", short="Adj. straddle (weekly)",
         family="adjusted-straddle", role="candidate", slot="weekly",
         file="adjusted-straddle-half-add/adjusted_straddle_half_add_2020_2026_expiry_otm_exit1early_stale_nobal_cap3_ci60_cycles.csv",
         summary="adjusted-straddle-half-add/adjusted_straddle_half_add_2020_2026_expiry_otm_exit1early_stale_nobal_cap3_ci60_summary.md",
         qty_col="lot_size", exit="exit_date", capital=647000, expected=793240.0,
         what="The repo's final adjusted-straddle spec: 1 lot ATM straddle sold the session after the previous expiry, adjusted with hourly checks using the same half-trigger add/unwind rules, and closed one session before expiry.",
         rules=["Entry 09:20 the first session after the previous weekly expiry, 1 lot ATM",
                "Hourly checks; add/roll/unwind rules as the daily version, 3-leg cap",
                "Exit 15:20 one session before expiry; no stop loss",
                "Costs: Rs 30/order. Capital = estimated peak margin (Rs 6.47L)"]),
    dict(id="sma_itm200", name="25-SMA Overnight Short, ITM 200", short="25-SMA overnight ITM200",
         family="25ma-overnight", role="candidate", slot="directional",
         file="25ma-overnight/short-offsets/short_atm_nifty_ma_weekly_overnight_offsets_2020_2026_daywise.csv",
         group=("range_label", "ITM_200"),
         summary="25ma-overnight/short-offsets/short_atm_nifty_ma_weekly_overnight_offsets_2020_2026_summary.md",
         qty_col="qty", exit="next_trading_day", capital=1000000, expected=1824282.0,
         what="Directional overnight trade: at the close, if NIFTY is above its 25-period SMA on 15-minute bars it sells a put 200 points in the money (below the SMA it sells a call), and exits next session. The profit is directional, not premium decay.",
         rules=["Signal: last fully closed 15-minute bar vs its 25-SMA",
                "Sell the option 200 points ITM on the side the trend favours, weekly expiry",
                "Hold overnight, exit next session",
                "Capital base Rs 10L"]),
    dict(id="supertrend", name="Supertrend Synthetic Future", short="Supertrend future",
         family="futures-options-hybrid", role="candidate", slot="directional",
         file="futures-options-hybrid/futures_options_hybrid_supertrend_trades.csv",
         group=("variant", "fut"), date_col="entry_ts",
         summary="futures-options-hybrid/futures_options_hybrid_supertrend_summary.md",
         qty_col="qty", exit="exit_ts", capital=250000, expected=771407.05,
         what="Trend follower: Supertrend(10, 3) on 15-minute NIFTY. Long a synthetic future (long ATM call + short ATM put) when the trend is up, short when it is down, flip on every signal and roll at expiry. 65 qty, unhedged.",
         rules=["Supertrend ATR 10, multiplier 3, 15-minute spot; act after the bar closes",
                "Synthetic future = long CE + short PE at the same ATM strike (reverse for short)",
                "Hold flip-to-flip, rolling weekly at expiry 15:15",
                "Full statutory costs + 0.5 pt slippage per fill. Capital Rs 2.5L"]),
    # ---------------- shown for contrast, never traded by the playbook -------------
    dict(id="combined_human", name="Human-Compatible 25-SMA Intraday", short="Human-compatible",
         family="combined-human", role="avoid", slot=None,
         file="combined-human/combined_human_strategy_2020_2026_daywise.csv",
         qty_from=("combined-human/combined_human_strategy_2020_2026_trades.csv", "qty"),
         summary="combined-human/combined_human_strategy_2020_2026_summary.md",
         exit="same", capital=1000000, expected=-341725.0,
         what="Sells ATM options on a 25-SMA signal with 15-minute checks, GTT stop (2.5x) and target (0.4x), and a 2-stop daily cap.",
         rules=["Loses overall: -Rs 3.42L on Rs 10L"]),
    dict(id="sma_intraday", name="25-SMA Intraday Trailing", short="25-SMA intraday",
         family="25ma-intraday", role="avoid", slot=None,
         file="25ma-intraday/base/short_atm_nifty_ma_weekly_intraday_trailing_2020_2026_daywise.csv",
         qty_from=("25ma-intraday/base/short_atm_nifty_ma_weekly_intraday_trailing_2020_2026_trades.csv", "qty"),
         summary="25ma-intraday/base/short_atm_nifty_ma_weekly_intraday_trailing_2020_2026_summary.md",
         exit="same", capital=300000, expected=-1415087.0,
         what="Intraday short ATM option on a 25-SMA signal with a trailing stop.",
         rules=["Loses overall: -Rs 14.15L"]),
    dict(id="ic_expiry", name="Expiry-Day Iron Condor", short="Iron condor (expiry)",
         family="iron-condor", role="avoid", slot=None,
         file="iron-condor/nifty_iron_condor_weekly_expiry_2020_2026_daywise.csv",
         summary=None, qty_col="lot_size", exit="same", capital=1000000, expected=None,
         what="Defined-risk short premium on expiry day.", rules=["Loses in every VIX band"]),
    dict(id="ic_intraday", name="Intraday Iron Condor", short="Iron condor (intraday)",
         family="iron-condor", role="avoid", slot=None,
         file="iron-condor/intraday_iron_condor_weekly_2020_2026_daywise.csv",
         summary=None, qty_col="lot_size", exit="same", capital=1000000, expected=-2287218.0,
         what="Defined-risk short premium, intraday.", rules=["Loses in every VIX band"]),
    dict(id="ss800", name="Short Strangle 800", short="Short strangle 800",
         family="short-strangle-800", role="avoid", slot=None,
         file="short-strangle-800/short_strangle_800_intraday_2020_2026_daywise.csv",
         summary="short-strangle-800/short_strangle_800_intraday_2020_2026_summary.md",
         qty_col="qty", exit="same", capital=300000, expected=-241311.0,
         what="Daily 09:45 strangle 800 points OTM with a 2x stop per leg.", rules=["Loses in every VIX band; costs exceed the tiny premium"]),
    dict(id="ladder", name="Call Ladder 1x3x2", short="Call ladder",
         family="call-ladder-132", role="avoid", slot=None,
         file="call-ladder-132/call_ladder_132_weekly_2020_2026_trades.csv",
         summary="call-ladder-132/call_ladder_132_weekly_2020_2026_summary.md",
         qty_col="lot_size", exit="exit_date", capital=100000, expected=-73547.0,
         what="Weekly +1/-3/+2 call ladder.", rules=["Loses in every VIX band"]),
    dict(id="adj_strangle", name="Expiry-Day Adjusting Strangle", short="Adjusting strangle",
         family="expiry-day-adjusting-strangle", role="avoid", slot=None,
         file="expiry-day-adjusting-strangle/expiry_day_adjusting_strangle_nifty_p10-20_tgt1300_sl2600_fb5_slip1_trades.csv",
         summary=None, qty_col="qty", exit="same", capital=300000, expected=None,
         what="Expiry-day premium-band strangle that adjusts the tested side.", rules=["Loses in every VIX band"]),
]

SLOTS = {
    "intraday": dict(name="Intraday premium slot", note="One short-straddle strategy per session; the best one switched ON for today's band"),
    "weekly": dict(name="Weekly adjusted sleeve", note="Opened at the weekly entry if its band is ON; runs to its own exit"),
    "directional": dict(name="Directional sleeves", note="Each gated at entry; an open holding is never closed by a band change"),
}
PORTFOLIO_CAPITAL = 1106950 + 647000 + 1000000 + 250000  # intraday slot (largest member margin) + weekly + 25-SMA + Supertrend

# How much screen time each strategy needs once its orders are in.
# level 0 = none (every exit is a resting stop or a timed order), 1 = one check a day, 2 = continuous.
MONITOR = {
    "straddle50": (0, "None: sell at 09:20, place both stop orders at once, timed exit 15:20"),
    "exp_straddle": (0, "None: same order set, expiry days only"),
    "exp_str100": (0, "None: same order set, expiry days only"),
    "sma_itm200": (1, "One check about 15:15 to read the 25-SMA signal; next-day exit is a fixed-time order"),
    "adj_weekly": (2, "Hourly checks to add, roll and unwind legs"),
    "adj_daily": (2, "Every minute: adds, rolls and unwinds react to the live CE/PE ratio"),
    "supertrend": (2, "Every 15 minutes, to act on Supertrend flips"),
    "combined_human": (2, "Every 15 minutes"),
    "sma_intraday": (2, "Continuous: trailing stop and re-entries"),
    "ic_expiry": (0, "None: stops placed at entry"),
    "ic_intraday": (1, "Low"),
    "ss800": (0, "None: stops placed at entry"),
    "ladder": (1, "Daily P/L check for the +/-Rs 1,000 exit"),
    "adj_strangle": (2, "Continuous: adjusts the tested side"),
}
# The two no-monitoring books: (ids, capital base, label)
NOMON_BOOKS = {
    "zero": ({"straddle50", "exp_straddle"}, 1106950, "Zero-touch: intraday straddles only"),
    "oneck": ({"straddle50", "exp_straddle", "sma_itm200"}, 1106950 + 1000000, "One check a day: + 25-SMA overnight"),
}


# --------------------------------------------------------------------------
def lot_for(expiry: str) -> int:
    return next(l for end, l in LOT_ERAS if expiry[:10] <= end)


def load_series(path: Path, date_col: str, val_col: str):
    out = []
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            out.append((r[date_col][:10], float(r[val_col])))
    out.sort()
    return out


def is_traded(r: dict) -> bool:
    if "status" in r and r["status"] is not None:
        return r["status"].strip().upper() == "TRADED"
    if "traded" in r and r["traded"] is not None:
        return r["traded"].strip().upper() in ("YES", "1", "TRUE")
    return not (r.get("skip_reason") or "").strip()


def load_strategy(s: dict, prior_vix, prior_spot) -> list[dict]:
    qty_map = {}
    if s.get("qty_from"):
        f, c = s["qty_from"]
        with open(RES / f, newline="") as fh:
            for r in csv.DictReader(fh):
                try:
                    qty_map.setdefault(r["entry_date"][:10], float(r[c]))
                except (KeyError, ValueError):
                    pass
    trades = []
    dc = s.get("date_col", "entry_date")
    with open(RES / s["file"], newline="") as fh:
        rd = csv.DictReader(fh)
        if dc not in rd.fieldnames:
            dc = "date"
        pc = "net_pnl" if "net_pnl" in rd.fieldnames else "net_rupees"
        for r in rd:
            if s.get("group") and r.get(s["group"][0]) != s["group"][1]:
                continue
            if not is_traded(r):
                continue
            d = r[dc][:10]
            p = float(r[pc])
            if s.get("qty_fixed"):
                q = float(s["qty_fixed"])
            elif s.get("qty_col") and r.get(s["qty_col"]):
                q = float(r[s["qty_col"]])
                if s["qty_col"] == "lot_size":
                    q *= float(r.get("lots") or r.get("units") or 1)
            elif d in qty_map:
                q = qty_map[d]
            else:
                exp = r.get("expiry_date") or r.get("expiry") or d
                q = float(lot_for(exp))
            ex = s["exit"]
            if ex == "same":
                xd = d
            else:
                xd = (r.get(ex) or d)[:10] or d
            v, sp = prior_vix(d), prior_spot(d)
            trades.append(dict(d=d, x=max(xd, d), pnl=p, q=q, vix=v,
                               bps=(p / q / sp * 1e4) if (sp and q) else None))
    trades.sort(key=lambda t: t["d"])
    total = sum(t["pnl"] for t in trades)
    if s.get("expected") is not None and abs(total - s["expected"]) > 1.0:
        raise SystemExit(f"{s['id']}: traded rows sum to {total:,.2f}, summary says {s['expected']:,.2f}")
    return trades


def band_of(v: float) -> int:
    return next(i for i, (a, b) in enumerate(BANDS) if a <= v < b)


def stats(xs: list[float]) -> dict:
    n = len(xs)
    if n == 0:
        return dict(n=0, mean=None, t=None, win=None)
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else 0.0
    t = m / (sd / math.sqrt(n)) if sd > 0 else 0.0
    return dict(n=n, mean=round(m, 3), t=round(t, 2), win=round(100 * sum(x > 0 for x in xs) / n, 1))


def band_rule(trades: list[dict]) -> list[dict]:
    """Per band: stats + ON/OFF under the fixed rule."""
    by = defaultdict(list)
    for t in trades:
        if t["vix"] is not None and t["bps"] is not None:
            by[band_of(t["vix"])].append(t["bps"])
    out = []
    for i in range(len(BANDS)):
        st = stats(by[i])
        # "evidence" rule: ON only when the band has shown a positive edge
        st["on"] = bool(st["n"] >= MIN_N and st["mean"] > 0 and st["t"] >= MIN_T)
        # "veto" rule: ON unless the band has shown a losing edge
        st["ok"] = not bool(st["n"] >= MIN_N and st["mean"] < 0 and st["t"] <= -MIN_T)
        out.append(st)
    return out


def max_dd(points):
    peak = dd = eq = 0.0
    for _, p in points:
        eq += p
        peak = max(peak, eq)
        dd = max(dd, peak - eq)
    return dd


def cagr(capital: float, pnl: float, years: float) -> float:
    if years <= 0:
        return 0.0
    end = capital + pnl
    if end <= 0:
        return -100.0
    return 100 * ((end / capital) ** (1 / years) - 1)


# --------------------------------------------------------------------------
def run_portfolio(variant: str, data: dict, rules_full: dict, rules_wf: dict, start: str, end: str, ids=None):
    """Returns per-day rows and booked P/L events.

    variant: 'always' (no gate; intraday slot = daily adjusted straddle, or the
             50%-SL straddle when the book excludes it),
             'insample' (rules fitted on all data), 'walkforward'; '_veto' suffix
             switches from the evidence rule to the veto rule.
    ids:     restrict the book to these strategy ids (e.g. the no-monitoring set).
    """
    cand = [s for s in STRATS if s["role"] == "candidate" and (ids is None or s["id"] in ids)]
    always_pick = "adj_daily" if any(s["id"] == "adj_daily" for s in cand) else "straddle50"

    key = "ok" if variant.endswith("_veto") else "on"
    fit = variant.replace("_veto", "")
    priority = {"adj_daily": 0.002, "straddle50": 0.001, "exp_straddle": 0.0}  # tie-break with no evidence

    def rule(sid, d, band):
        if variant == "always":
            return True, None
        r = rules_full[sid] if fit == "insample" else rules_wf[sid].get(int(d[:4]))
        if r is None:
            return False, None
        m = r[band]["mean"] if r[band]["n"] >= MIN_N else 0.0
        return r[band][key], (m or 0.0) + priority.get(sid, 0.0)

    events = []        # (exit_date, sid, pnl)
    picks = {}         # entry date -> chosen intraday strategy
    intraday = [s for s in cand if s["slot"] == "intraday"]
    by_date = {s["id"]: {t["d"]: t for t in data[s["id"]]} for s in intraday}
    all_days = sorted({d for s in intraday for d in by_date[s["id"]]} )
    for d in all_days:
        if not (start <= d <= end):
            continue
        best = None
        for s in intraday:
            t = by_date[s["id"]].get(d)
            if not t or t["vix"] is None:
                continue
            if variant == "always":
                if s["id"] == always_pick:
                    best = (0, s["id"], t)
                continue
            on, mean = rule(s["id"], d, band_of(t["vix"]))
            if on and (best is None or mean > best[0]):
                best = (mean, s["id"], t)
        picks[d] = best[1] if best else None
        if best:
            events.append((best[2]["x"], best[1], best[2]["pnl"]))
    for s in cand:
        if s["slot"] == "intraday":
            continue
        for t in data[s["id"]]:
            if not (start <= t["d"] <= end) or t["vix"] is None:
                continue
            on, _ = rule(s["id"], t["d"], band_of(t["vix"]))
            if on:
                events.append((t["x"], s["id"], t["pnl"]))
    events.sort()
    return events, picks


def summarise(events, capital, start, end):
    daily = defaultdict(float)
    sleeves = defaultdict(float)
    yearly = defaultdict(float)
    for x, sid, p in events:
        daily[x] += p
        sleeves[sid] += p
        yearly[x[:4]] += p
    pts = sorted(daily.items())
    total = sum(p for _, p in pts)
    y0, y1 = date.fromisoformat(start), date.fromisoformat(end)
    years = (y1 - y0).days / 365.25
    eq, curve = 0.0, []
    for d, p in pts:
        eq += p
        curve.append([d, round(eq)])
    wins = sum(1 for _, p in pts if p > 0)
    return dict(total=round(total), maxdd=round(max_dd(pts)), cagr=round(cagr(capital, total, years), 2),
                capital=capital, days=len(pts), win_days=round(100 * wins / len(pts), 1) if pts else 0,
                years=round(years, 2), yearly={k: round(v) for k, v in sorted(yearly.items())},
                sleeves={k: round(v) for k, v in sleeves.items()}, curve=curve)


# --------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vix-file", default=str(BT / "data/india_vix_daily.csv"))
    ap.add_argument("--spot-file", default=str(REPO / "nifty/NIFTY50_INDEX_5m_last_7y.csv"))
    ap.add_argument("--results-dir", default=str(RES / "vix-playbook"))
    ap.add_argument("--site-dir", default=str(BT / "site/vix-playbook"))
    args = ap.parse_args()

    vix = load_series(Path(args.vix_file), "date", "close")
    vd = [d for d, _ in vix]
    spot_by_day = {}
    with open(args.spot_file, newline="") as fh:
        for r in csv.DictReader(fh):
            spot_by_day[r["timestamp"][:10]] = float(r["close"])  # last bar wins
    sd = sorted(spot_by_day)

    def prior_vix(d):
        i = bisect.bisect_left(vd, d) - 1
        return vix[i][1] if i >= 0 and d <= vd[-1] else None

    def prior_spot(d):
        i = bisect.bisect_left(sd, d) - 1
        return spot_by_day[sd[i]] if i >= 0 else None

    data = {s["id"]: load_strategy(s, prior_vix, prior_spot) for s in STRATS}

    # ---- per-strategy stats ----
    rules_full, rules_wf, strat_out = {}, {}, []
    for s in STRATS:
        tr = data[s["id"]]
        rules_full[s["id"]] = band_rule(tr)
        rules_wf[s["id"]] = {y: band_rule([t for t in tr if t["d"] < f"{y}-01-01"]) for y in range(WF_START, 2027)}
        eras = {}
        for era, lo, hi in (("2020-22", "2020", "2023"), ("2023-26", "2023", "2027")):
            eras[era] = [stats([t["bps"] for t in tr if lo <= t["d"] < hi and t["vix"] is not None and t["bps"] is not None and band_of(t["vix"]) == i])
                         for i in range(len(BANDS))]
        rupees = [0.0] * len(BANDS)
        for t in tr:
            if t["vix"] is not None:
                rupees[band_of(t["vix"])] += t["pnl"]
        yearly = defaultdict(float)
        for t in tr:
            yearly[t["x"][:4]] += t["pnl"]
        pts = sorted((t["x"], t["pnl"]) for t in tr)
        total = sum(t["pnl"] for t in tr)
        first, last = tr[0]["d"], tr[-1]["x"]
        yrs = (date.fromisoformat(last) - date.fromisoformat(first)).days / 365.25
        strat_out.append(dict(
            id=s["id"], name=s["name"], short=s["short"], family=s["family"], role=s["role"], slot=s["slot"],
            what=s["what"], rules=s["rules"], capital=s["capital"],
            monitor=MONITOR.get(s["id"], (2, "Not classified"))[0], monitor_text=MONITOR.get(s["id"], (2, "Not classified"))[1],
            summary=("../../results/" + s["summary"]) if s.get("summary") else None,
            doc=f"../../docs/results/{s['family']}.md",
            period=[first, last], trades=len(tr), total=round(total), maxdd=round(max_dd(pts)),
            cagr=round(cagr(s["capital"], total, yrs), 2),
            win=round(100 * sum(t["pnl"] > 0 for t in tr) / len(tr), 1),
            bands=rules_full[s["id"]], eras=eras, rupees=[round(x) for x in rupees],
            yearly={k: round(v) for k, v in sorted(yearly.items())},
            wf={y: [b["on"] for b in r] for y, r in rules_wf[s["id"]].items()},
        ))

    # ---- portfolios ----
    end = min(vd[-1], max(t["x"] for s in STRATS if s["role"] == "candidate" for t in data[s["id"]]))
    ports = {}
    pick_log = {}
    W = f"{WF_START}-01-01"
    for variant, start in (("always", "2020-01-01"), ("insample", "2020-01-01"), ("insample_veto", "2020-01-01"),
                           ("always_wf", W), ("insample_wf", W), ("insample_veto_wf", W),
                           ("walkforward", W), ("walkforward_veto", W)):
        base = variant[:-3] if variant.endswith("_wf") else variant
        ev, picks = run_portfolio(base, data, rules_full, rules_wf, start, end)
        ports[variant] = summarise(ev, PORTFOLIO_CAPITAL, start, end)
        ports[variant]["start"], ports[variant]["end"] = start, end
        pick_log[variant] = picks

    # pick shares + switch frequency for the walk-forward intraday slot
    def pick_stats(picks):
        days = sorted(picks)
        counts = defaultdict(int)
        switches = 0
        prev = "__start__"
        for d in days:
            counts[picks[d] or "flat"] += 1
            if prev != "__start__" and picks[d] != prev:
                switches += 1
            prev = picks[d]
        return dict(counts=dict(counts), switches=switches, days=len(days))

    for k in ports:
        ports[k]["picks"] = pick_stats(pick_log[k])

    # ---- no-monitoring books (same window and rules, restricted strategy set) ----
    nomon = {}
    for book, (ids, cap, label) in NOMON_BOOKS.items():
        nomon[book] = dict(label=label, ids=sorted(ids), capital=cap, variants={})
        for variant in ("always", "walkforward_veto", "walkforward"):
            ev, picks = run_portfolio(variant, data, rules_full, rules_wf, W, end, ids=ids)
            p = summarise(ev, cap, W, end)
            p["start"], p["end"], p["picks"] = W, end, pick_stats(picks)
            nomon[book]["variants"][variant] = p

    # ---- simple no-monitoring books: fixed strategy, optional VIX floor ----
    # priority: on each date take the first strategy in the list that traded that day.
    # The VIX >= 14 floor comes from looking at the band table (hindsight); it is
    # reported next to the unfiltered book so the reader can see what it is worth.
    def threshold_book(priority, floor, extra=()):
        by = [{t["d"]: t for t in data[i]} for i in priority]
        ev = []
        for d in sorted(set().union(*by)):
            if not (W <= d <= end):
                continue
            t = next((m[d] for m in by if d in m), None)
            if t and t["vix"] is not None and t["vix"] >= floor:
                ev.append((t["x"], priority[[m.get(d) for m in by].index(t)], t["pnl"]))
        for i in extra:
            ev += [(t["x"], i, t["pnl"]) for t in data[i] if W <= t["d"] <= end and t["vix"] is not None]
        return sorted(ev)

    simple_defs = [
        ("exp_straddle", "Expiry-day straddle", ["exp_straddle"], 0, (), 1106950, 0),
        ("exp_straddle_14", "Expiry-day straddle, VIX ≥ 14", ["exp_straddle"], 14, (), 1106950, 0),
        ("exp_str100", "Expiry-day strangle ±100", ["exp_str100"], 0, (), 1109225, 0),
        ("exp_str100_14", "Expiry-day strangle ±100, VIX ≥ 14", ["exp_str100"], 14, (), 1109225, 0),
        ("daily", "50%-SL straddle every session", ["exp_straddle", "straddle50"], 0, (), 1106950, 0),
        ("daily_14", "50%-SL straddle every session, VIX ≥ 14", ["exp_straddle", "straddle50"], 14, (), 1106950, 0),
        ("daily_14_sma", "Straddle VIX ≥ 14 + 25-SMA overnight ITM 200", ["exp_straddle", "straddle50"], 14, ("sma_itm200",), 2106950, 1),
    ]
    simple = []
    for key, label, prio, floor, extra, cap, touch in simple_defs:
        r = summarise(threshold_book(prio, floor, extra), cap, W, end)
        r.update(key=key, label=label, floor=floor, touch=touch, start=W, end=end)
        simple.append(r)
    for r in simple:
        print(f"  no-monitoring {r['key']:16s} net Rs {r['total']:>10,}  maxDD Rs {r['maxdd']:>9,}  CAGR {r['cagr']:6.2f}%")

    # ---- VIX context ----
    vix_daily = [[d, v] for d, v in vix]
    band_days = defaultdict(lambda: [0] * len(BANDS))
    for d, v in vix:
        band_days[d[:4]][band_of(v)] += 1
    recent = vix[-1]

    # daily playbook log (walk-forward) for the site's "what would it have done" table
    wf_log = []
    cand = [s for s in STRATS if s["role"] == "candidate"]
    for d, v in vix[-260:]:
        nxt = None  # the playbook decides the NEXT session from this close
        b = band_of(v)
        on = [s["id"] for s in cand if rules_full[s["id"]][b]["on"]]
        wf_log.append([d, v, b, on])

    out = dict(
        generated=date.today().isoformat(), bands=BAND_NAMES, min_n=MIN_N, min_t=MIN_T, wf_start=WF_START,
        vix=vix_daily, band_days={k: v for k, v in sorted(band_days.items())},
        latest_vix=dict(date=recent[0], close=recent[1], band=band_of(recent[1])),
        strategies=strat_out, slots=SLOTS, portfolio=ports, portfolio_capital=PORTFOLIO_CAPITAL, nomon=nomon, nomon_simple=simple,
        recent_log=wf_log[-30:],
    )

    site = Path(args.site_dir)
    site.mkdir(parents=True, exist_ok=True)
    (site / "data.js").write_text("window.PLAYBOOK = " + json.dumps(out, separators=(",", ":")) + ";\n", encoding="utf-8")

    res = Path(args.results_dir)
    res.mkdir(parents=True, exist_ok=True)
    for k in ("always", "insample", "insample_veto", "walkforward", "walkforward_veto"):
        with open(res / f"vix_playbook_{k}_daywise.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["date", "intraday_pick", "cumulative_net"])
            curve = dict(ports[k]["curve"])
            for d in sorted(set(curve) | set(pick_log[k])):
                w.writerow([d, pick_log[k].get(d, ""), curve.get(d, "")])
    write_summary(res / "vix_playbook_summary.md", out)
    print(f"wrote {site / 'data.js'} and {res}")
    for k, p in ports.items():
        print(f"{k:12s} {p['start']}..{p['end']}  net Rs {p['total']:>12,}  CAGR {p['cagr']:6.2f}%  maxDD Rs {p['maxdd']:>10,}  picks {p['picks']['counts']}")


def write_summary(path: Path, out: dict) -> None:
    S = {s["id"]: s for s in out["strategies"]}
    L = ["# VIX Playbook - strategies by India VIX band, and a VIX-switched portfolio", "",
         f"Generated {out['generated']} by `backtesting/python/vix-playbook/build_vix_playbook.py` from existing result CSVs. "
         "Browse it as a site: `python -m http.server 8000 -d backtesting`, then open http://localhost:8000/site/vix-playbook/.", "",
         "## Method", "",
         "- Band = India VIX close of the session before entry (no lookahead).",
         "- Metric = net P/L per share in basis points of the prior-session NIFTY close (removes lot-size eras and index level).",
         f"- A band is ON for a strategy when it has >= {out['min_n']} trades there, mean > 0 and t-stat >= {out['min_t']}.",
         f"- Walk-forward: rules for year Y use trades before Y only; test years {out['wf_start']}-2026.",
         f"- Portfolio capital base Rs {out['portfolio_capital']:,} (intraday slot at the expiry-day straddle's peak margin + weekly + 25-SMA + Supertrend bases).",
         "", "## Strategy x band, mean bps per share (ON bands marked *)", "",
         "| Strategy | " + " | ".join(out["bands"]) + " | Net P/L |", "|---|" + "---:|" * (len(out["bands"]) + 1)]
    for s in out["strategies"]:
        cells = []
        for b in s["bands"]:
            cells.append("-" if b["n"] < out["min_n"] else f"{b['mean']:+.1f}{'*' if b['on'] else ''} ({b['n']})")
        L.append(f"| {s['name']} | " + " | ".join(cells) + f" | Rs {s['total']:,} |")
    L += ["", "## Portfolio", "", "| Variant | Period | Net P/L | CAGR | Max DD | Win days |", "|---|---|---:|---:|---:|---:|"]
    names = dict(always="Always on (no VIX gate)", insample="Evidence rule, in-sample", insample_veto="Veto rule, in-sample",
                 always_wf="Always on", insample_wf="Evidence rule, in-sample", insample_veto_wf="Veto rule, in-sample",
                 walkforward="Evidence rule, walk-forward", walkforward_veto="Veto rule, walk-forward")
    for k, p in out["portfolio"].items():
        L.append(f"| {names[k]} | {p['start']} - {p['end']} | Rs {p['total']:,} | {p['cagr']:.2f}% | Rs {p['maxdd']:,} | {p['win_days']}% |")
    L += ["", "## Caveats", "",
          "- Bands were inspected before the rule was fixed; only the walk-forward row is free of that hindsight.",
          "- Cost models differ by strategy (flat Rs 25 vs full statutory); fills are at recorded prices, optimistic on gap days.",
          "- 351 of 392 days with VIX >= 20 are 2020-22; recent spikes (2024-26) behaved differently.",
          "- Capital bases are references, not SPAN margin; the daily adjusted straddle's Rs 3L base understates real margin."]
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
