"""REQUIRES YOUR OWN DATA. Analysis of end-of-day option-chain CSV files used by chapters 21-23 and the
figure scripts fig21-0x, fig22-01/02/03/05/06 and fig23-01/02 (the ones without a ``_model`` suffix).

This repository does not distribute those files. If you have a comparable export, put the CSVs in
figures/data/own/chains/ (git-ignored) or set HANDBOOK_OWN_DATA_DIR; the file names and columns are
listed in docs/RESEARCH_ARCHIVE.md. Without them every function here that reads data raises
MissingOwnData, and the scripts and notebook cells that call ``available()`` print SKIPPED and stop.
The ``*_model`` figure scripts use public data only and need none of this.

Conventions:
* short_premium_daily: one row per next-day expiry T per root (SPXW, SPY, QQQ). Entry is the T-1
  end-of-day chain, held to the close of T, settled at intrinsic. Sold at the bid, bought at the ask
  (pnl) or at mids (pnl_mid). Points, multiplier 100. This is an END-OF-DAY PROXY, not intraday 0DTE.
* Regimes used here (never pooled-only): trend = SPX close above/below its 200-session average at T-1;
  volatility = terciles of the entry-day VIX close on the SPXW sample (closes < 5 dropped).
* Chapter 22 presidential statements: pres_* functions below (public list figures/data/public/presidential_events.csv).
* DATA_CUTOFF (default 2026-10-31, override with HANDBOOK_DATA_CUTOFF=YYYY-MM-DD): every daily row is dropped
  before any computation when its date, expiry or window end is after the cutoff; the book uses 2026-10-31
  (last session Fri 2026-10-30). Aggregates over a window ending after the cutoff (Mag 7 OLS, pairwise
  correlations) are recomputed here from underlying_daily.csv (mag7_beta(), pairwise_corr(), mag7_corr_matrices()).
"""
from __future__ import annotations

import functools
import os
import pathlib

import numpy as np
import pandas as pd

from common import OWN_DATA


class MissingOwnData(FileNotFoundError):
    """Raised when a file you must supply yourself is not present."""


LB = OWN_DATA / "chains"
DATA_CUTOFF = pd.Timestamp(os.environ.get("HANDBOOK_DATA_CUTOFF", "2026-10-31"))
CUTOFF_COLS = ("date", "entry_date", "expiry", "end", "window_end")
STRATS = {"put_vert": "Put vertical 0.10Δ", "call_vert": "Call vertical 0.10Δ", "condor": "Iron condor",
          "bfly": "Iron butterfly ±1.5 IM", "strangle": "Short strangle 0.16Δ"}
SHORT = {"put_vert": "Put vert.\n0.10Δ", "call_vert": "Call vert.\n0.10Δ", "condor": "Iron\ncondor",
         "bfly": "Iron fly\n±1.5 IM", "strangle": "Strangle\n0.16Δ"}
TREND = ["bull", "bear"]
VOL = ["low", "mid", "high"]


def available(*names: str) -> bool:
    missing = [n for n in names if not (LB / n).exists()]
    if missing:
        print(f"SKIPPED: requires your own data: {', '.join(missing)} in {LB} (not distributed with this repository)")
    return not missing


def last_session() -> pd.Timestamp:
    """Last SPX session on or before DATA_CUTOFF in the export."""
    return spx_close().index.max()


@functools.lru_cache(None)
def read(name: str, cutoff: bool = True) -> pd.DataFrame:
    """Read an export file; with cutoff=True drop every row dated after DATA_CUTOFF (date, entry, expiry, window end).
    Files keyed only by calendar year (verification_pairwise_corr_*, verification_beta_by_year) cannot be cut this
    way; use pairwise_corr() / mag7_beta() instead."""
    if not (LB / name).exists():
        raise MissingOwnData(f"{name} not found in {LB}. This file must come from your own end-of-day option-chain data; see docs/RESEARCH_ARCHIVE.md.")
    df = pd.read_csv(LB / name)
    for c in ("date", "entry_date", "expiry", "start", "end", "window_start", "window_end"):
        if c in df.columns:
            df[c] = pd.to_datetime(df[c], errors="coerce")
    if cutoff:
        for c in CUTOFF_COLS:
            if c in df.columns:
                df = df[~(df[c] > DATA_CUTOFF)]
    return df.reset_index(drop=True)


@functools.lru_cache(None)
def spx_close() -> pd.Series:
    u = read("underlying_daily.csv")
    return u[u.symbol == "SPX"].set_index("date").close.sort_index()


@functools.lru_cache(None)
def premium() -> pd.DataFrame:
    """short_premium_daily with the 200-day trend and VIX-tercile regimes known at the entry close."""
    s = read("short_premium_daily.csv").copy()
    px = spx_close()
    sma = px.rolling(200).mean()
    s["trend"] = np.where(s.entry_date.map(px) > s.entry_date.map(sma), "bull", "bear")
    s.loc[s.entry_date.map(sma).isna(), "trend"] = np.nan
    v = s.vix_entry.where(s.vix_entry >= 5)
    spx = (s.underlying == "SPXW") & v.notna()
    terc = pd.qcut(v[spx].rank(method="first"), 3, labels=VOL)   # 687 / 686 / 687 SPXW days at the 2026-10-31 cutoff
    edges = [v[spx][terc == "low"].max(), v[spx][terc == "mid"].max()]
    s["vix_tercile"] = pd.cut(v, [-np.inf, edges[0], edges[1], np.inf], labels=VOL)
    s.loc[spx, "vix_tercile"] = terc
    s.attrs["vix_edges"] = tuple(float(x) for x in edges)
    for k in STRATS:
        if k != "strangle":
            s[f"{k}_r"] = s[f"{k}_pnl"] / s[f"{k}_max_loss"].where(s[f"{k}_max_loss"] > 0)
    s["strangle_r_im"] = s.strangle_pnl / s.implied_move      # no finite max loss: per straddle unit
    s["realized_abs"] = (s.close - s.prev_close).abs()
    s["hit_straddle"] = s.realized_abs < s.implied_move
    s["iv_move"] = s.prev_close * s.atm_iv * np.sqrt(1 / 365.25)
    s["hit_iv1sd"] = (s.realized_abs < s.iv_move).where(s.atm_iv > 0)
    return s


def strategy_table(df: pd.DataFrame, by=("trend", "vix_tercile")) -> pd.DataFrame:
    """Win rate, mean pnl (points, bid/ask and mid), pnl per unit max loss, 5th percentile and worst."""
    rows = []
    for k, name in STRATS.items():
        col = f"{k}_pnl"
        d = df.dropna(subset=[col])
        for key, g in d.groupby(list(by), observed=True) if by else [("ALL", d)]:
            r = g["strangle_r_im"] if k == "strangle" else g[f"{k}_r"]
            rows.append({**dict(zip(by, key if isinstance(key, tuple) else (key,))), "strategy": name, "n": len(g),
                         "win_rate": g[f"{k}_win"].mean() * 100, "mean_pnl": g[col].mean(),
                         "mean_pnl_mid": g[f"{k}_pnl_mid"].mean(), "mean_r": r.mean(),
                         "p5_pnl": g[col].quantile(0.05), "worst_pnl": g[col].min(), "p5_r": r.quantile(0.05)})
    return pd.DataFrame(rows)


def hit_rates(s: pd.DataFrame) -> pd.DataFrame:
    """SPXW: realised |close-to-close| inside (a) the traded ATM straddle mid, (b) the stored-IV 1σ move."""
    x = s[(s.underlying == "SPXW")].dropna(subset=["trend"])
    out = []
    for keys, g in [(("ALL", "ALL"), x)] + [((t, "ALL"), g) for t, g in x.groupby("trend")] + \
            [(("ALL", v), g) for v, g in x.groupby("vix_tercile", observed=True)] + \
            [(k, g) for k, g in x.groupby(["trend", "vix_tercile"], observed=True)]:
        out.append({"trend": keys[0], "vix_tercile": keys[1], "n": len(g),
                    "hit_straddle_pct": g.hit_straddle.mean() * 100, "n_iv": int(g.hit_iv1sd.notna().sum()),
                    "hit_iv1sd_pct": g.hit_iv1sd.mean() * 100,
                    "median_straddle_over_iv_move": (g.implied_move / g.iv_move).median()})
    return pd.DataFrame(out)


def events_joined() -> pd.DataFrame:
    """Tariff events (figures/data/public/tariff_events.csv) joined to gaps and SPXW/SPY/QQQ strategy rows."""
    from book import tariff_events
    ev = tariff_events()
    ev = ev[ev.effective_trading_day <= DATA_CUTOFF].drop_duplicates("effective_trading_day")
    g = read("gaps_daily.csv")
    s = premium()
    sym = {"SPXW": "SPX", "SPY": "SPY", "QQQ": "QQQ"}
    s = s.assign(symbol=s.underlying.map(sym)).merge(
        g[["date", "symbol", "overnight_gap_pct", "open_to_close_pct", "close_to_close_pct"]],
        on=["date", "symbol"], how="left")
    e = ev.set_index("effective_trading_day")[["timing", "direction", "status"]]
    s = s.join(e, on="date")
    s["event"] = s.timing.notna()
    s["group"] = np.where(s.event, s.timing.fillna(""), "no event")
    return s


def gaps_with_events() -> pd.DataFrame:
    from book import tariff_events
    ev = tariff_events()
    ev = ev[ev.effective_trading_day <= DATA_CUTOFF].drop_duplicates("effective_trading_day").set_index("effective_trading_day")
    g = read("gaps_daily.csv")
    g = g[(g.date >= "2018-01-01")].join(ev[["timing", "direction", "status"]], on="date")
    g["event"] = g.timing.notna()
    return g


# ---- Presidential statements (ch22): public event list x SPX/SPY/QQQ bars x next-day short premium -------------
# Port of the ch22 event analysis. Rules:
# * channel == non_presidential rows (retaliation, court rulings) are dropped, and their sessions are also removed
#   from the non-event baseline.
# * `date` is the reaction session (after-close/weekend statements are already dated to the next session).
#   Rows are deduped to one per session: timing_group = off_hours (only pre_open/after_close/weekend rows),
#   intraday (only intraday rows) or mixed (both). direction = the common direction, else "mixed".
# * Off-hours sessions are measured by |open / prior close - 1|; intraday sessions by |close / open - 1| and
#   (high - low) / open. The export has no intraday bars: the move from the statement time to the close cannot be
#   measured, and open-to-close includes the part of the session before the statement.
# * Window 2018-01-01 to DATA_CUTOFF. Sessions with no bar in the export (data gaps) are left out, never filled.
PRES_START = pd.Timestamp("2018-01-01")
PRES_OFF = {"pre_open", "after_close", "weekend"}
PRES_GROUPS = ["off_hours", "intraday", "mixed"]
PRES_PERIODS = ["2018-2020", "2021-2024", "2025-2026"]


def pres_period(d: pd.Timestamp) -> str:
    return "2018-2020" if d.year <= 2020 else ("2021-2024" if d.year <= 2024 else "2025-2026")


def pres_sessions(verified_only: bool = False) -> pd.DataFrame:
    """One row per reaction session of the presidential-statement list (non_presidential rows dropped)."""
    from book import presidential_events
    ev = presidential_events()
    if verified_only:
        ev = ev[ev.verified]
    ev = ev[ev.channel != "non_presidential"]
    rows = []
    for d, x in ev.groupby("date"):
        tim = set(x.timing)
        off, intr = bool(tim & PRES_OFF), "intraday" in tim
        dirs = set(x.direction)
        rows.append({"date": d, "n_rows": len(x), "timings": "|".join(sorted(tim)),
                     "timing_group": "mixed" if off and intr else ("off_hours" if off else "intraday"),
                     "any_off": off, "any_intraday": intr,
                     "direction": dirs.pop() if len(dirs) == 1 else "mixed",
                     "categories": "|".join(sorted(set(x.category))), "channels": "|".join(sorted(set(x.channel))),
                     "verified_all": bool(x.verified.all()), "verified_any": bool(x.verified.any()),
                     "statement_time_et": "|".join(sorted(set(x.statement_time_et.dropna()))),
                     "description": " || ".join(x.description)})
    s = pd.DataFrame(rows)
    s = s[(s.date >= PRES_START) & (s.date <= DATA_CUTOFF)].reset_index(drop=True)
    s["period"] = s.date.map(pres_period)
    return s


def pres_excluded_dates() -> set:
    """Sessions of non_presidential rows: kept out of both the event sets and the non-event baseline."""
    from book import presidential_events
    ev = presidential_events()
    return set(ev[ev.channel == "non_presidential"].date)


@functools.lru_cache(None)
def pres_bars() -> pd.DataFrame:
    """gaps_daily (SPX, SPY, QQQ) from 2018-01-01 to the cutoff, with high/low from underlying_daily."""
    g = read("gaps_daily.csv")
    u = read("underlying_daily.csv")
    u = u[u.symbol.isin(["SPX", "SPY", "QQQ"])][["date", "symbol", "high", "low"]]
    g = g.merge(u, on=["date", "symbol"], how="left")
    g = g[(g.date >= PRES_START) & (g.date <= DATA_CUTOFF)].copy()
    g["hl_open_pct"] = (g.high - g.low) / g.open * 100
    g["abs_gap"] = g.overnight_gap_pct.abs()
    g["abs_oc"] = g.open_to_close_pct.abs()
    g["abs_cc"] = g.close_to_close_pct.abs()
    g["period"] = g.date.map(pres_period)
    return g.reset_index(drop=True)


def _dstats(x: pd.Series) -> dict:
    x = x.dropna()
    if not len(x):
        return {"n": 0}
    return {"n": len(x), "mean": x.mean(), "median": x.median(), "p90": x.quantile(0.9),
            "gt1": (x > 1).mean() * 100, "gt2": (x > 2).mean() * 100, "small_n": len(x) < 10}


def pres_moves(s: pd.DataFrame | None = None, symbols=("SPX", "SPY", "QQQ")) -> pd.DataFrame:
    """Move size (%) on event sessions vs the non-event baseline, per symbol and period (incl. 'all').
    Off-hours events: abs_gap; intraday events: abs_oc and hl_open_pct; all events: abs_cc."""
    s = pres_sessions() if s is None else s
    evd = set(s.date)
    base_out = evd | pres_excluded_dates()
    g = pres_bars()
    rows = []
    for sym in symbols:
        G = g[g.symbol == sym]
        base = G[~G.date.isin(base_out)]
        off, intr = G[G.date.isin(set(s[s.any_off].date))], G[G.date.isin(set(s[s.any_intraday].date))]
        groups = [("off_hours_events", "abs_gap", off), ("non_event", "abs_gap", base),
                  ("intraday_events", "abs_oc", intr), ("non_event", "abs_oc", base),
                  ("intraday_events", "hl_open_pct", intr), ("non_event", "hl_open_pct", base),
                  ("all_events", "abs_cc", G[G.date.isin(evd)]), ("non_event", "abs_cc", base)]
        for per in ["all", *PRES_PERIODS]:
            for grp, met, D in groups:
                DD = D if per == "all" else D[D.period == per]
                rows.append({"symbol": sym, "period": per, "group": grp, "metric": met, **_dstats(DD[met])})
    return pd.DataFrame(rows)


def pres_direction_category(s: pd.DataFrame | None = None) -> pd.DataFrame:
    """SPX signed and absolute means (%) by direction and by category (a two-category session counts in both)."""
    s = pres_sessions() if s is None else s
    g = pres_bars()
    G = g[g.symbol == "SPX"].merge(s, on=["date", "period"])
    ex = G.assign(category=G.categories.str.split("|")).explode("category")
    rec = []
    for dim, D in [("direction", G), ("category", ex)]:
        for val, x in D.groupby(dim):
            o, i = x[x.any_off], x[x.any_intraday]
            rec.append({"dim": dim, "value": val, "n_sessions": len(x),
                        "n_off": int(o.overnight_gap_pct.notna().sum()), "off_gap_signed_mean": o.overnight_gap_pct.mean(),
                        "off_gap_abs_mean": o.abs_gap.mean(),
                        "n_intraday": int(i.open_to_close_pct.notna().sum()),
                        "intr_oc_signed_mean": i.open_to_close_pct.mean(), "intr_oc_abs_mean": i.abs_oc.mean(),
                        "cc_signed_mean": x.close_to_close_pct.mean(), "cc_abs_mean": x.abs_cc.mean(),
                        "small_n": len(x) < 10})
    return pd.DataFrame(rec)


@functools.lru_cache(None)
def _pres_premium() -> pd.DataFrame:
    sp = read("short_premium_daily.csv")
    return sp[(sp.date >= PRES_START) & (sp.date <= DATA_CUTOFF)].copy()


def pres_premium(s: pd.DataFrame | None = None) -> pd.DataFrame:
    """short_premium_daily rows (SPXW/SPY/QQQ) with grp = off_hours / intraday / mixed / non_event /
    non_presidential_excluded and the session period."""
    s = pres_sessions() if s is None else s
    P = _pres_premium().merge(s[["date", "timing_group"]], on="date", how="left")
    P["grp"] = P.timing_group.fillna("non_event")
    P.loc[P.date.isin(pres_excluded_dates()) & P.timing_group.isna(), "grp"] = "non_presidential_excluded"
    P["period"] = P.date.map(pres_period)
    return P


def _outcome(x: pd.DataFrame, k: str) -> dict:
    x = x.dropna(subset=[f"{k}_pnl"])
    if not len(x):
        return {"n": 0}
    p = x[f"{k}_pnl"]
    return {"n": len(x), "win_rate": x[f"{k}_win"].mean() * 100, "mean_pnl": p.mean(), "median_pnl": p.median(),
            "p5": p.quantile(0.05), "worst": p.min(), "worst_date": x.loc[p.idxmin(), "date"].date(),
            "small_n": len(x) < 10}


def pres_outcomes(s: pd.DataFrame | None = None, roots=("SPXW", "SPY", "QQQ"), by_period: bool = False) -> pd.DataFrame:
    """Win rate, mean / median / 5th percentile / worst P/L (points) of the five structures: all events, by timing
    group, and non-event sessions (non_presidential sessions excluded). by_period: events vs non-event per period."""
    s = pres_sessions() if s is None else s
    P = pres_premium(s)
    P = P[P.grp != "non_presidential_excluded"]
    rows = []
    for root in roots:
        R = P[P.underlying == root]
        for k in STRATS:
            if by_period:
                for per in ("2018-2020", "2025-2026"):
                    Q = R[R.period == per]
                    for grp, x in [("events", Q[Q.grp != "non_event"]), ("non_event", Q[Q.grp == "non_event"])]:
                        o = _outcome(x, k)
                        if o["n"]:
                            rows.append({"root": root, "period": per, "group": grp, "strategy": k, **o})
            else:
                for grp in ["all_events", *PRES_GROUPS, "non_event"]:
                    x = R[R.grp != "non_event"] if grp == "all_events" else R[R.grp == grp]
                    rows.append({"root": root, "strategy": k, "group": grp, **_outcome(x, k)})
    return pd.DataFrame(rows)


def pres_coverage(s: pd.DataFrame | None = None) -> pd.DataFrame:
    """Per event session: is there an SPXW / SPY / QQQ next-day row, and an SPX bar with a gap."""
    s = pres_sessions() if s is None else s
    sp, g = _pres_premium(), pres_bars()
    cov = s[["date", "timing_group"]].copy()
    for root in ("SPXW", "SPY", "QQQ"):
        cov[f"{root}_row"] = cov.date.isin(set(sp[sp.underlying == root].date))
    cov["SPX_bar"] = cov.date.isin(set(g[(g.symbol == "SPX") & g.overnight_gap_pct.notna()].date))
    return cov


def pres_top(s: pd.DataFrame | None = None, n: int = 10, require_straddle: bool = False) -> pd.DataFrame:
    """Event sessions ranked by |SPX move|: the gap for off-hours sessions, open-to-close for intraday ones, the
    larger of the two for mixed. Joined to the SPXW straddle at the prior close and the realised |close-to-close|."""
    s = pres_sessions() if s is None else s
    g = pres_bars()
    G = g[g.symbol == "SPX"].merge(s, on=["date", "period"])
    G["move_used"] = np.where(G.timing_group == "intraday", G.open_to_close_pct,
                              np.where(G.timing_group == "off_hours", G.overnight_gap_pct, np.nan))
    m = G.timing_group == "mixed"
    G.loc[m, "move_used"] = [a if abs(a) >= abs(b) else b
                             for a, b in zip(G.loc[m, "overnight_gap_pct"], G.loc[m, "open_to_close_pct"])]
    G["move_metric"] = G.timing_group.map({"intraday": "open_to_close", "off_hours": "gap", "mixed": "larger_of_gap_oc"})
    sp = _pres_premium()
    X = sp[sp.underlying == "SPXW"][["date", "implied_move", "prev_close", "close", "strangle_pnl", "strangle_credit",
                                     "bfly_pnl", "condor_pnl"]]
    X = X.assign(realized_cc_pts=(X.close - X.prev_close).abs()).drop(columns=["close", "prev_close"])
    G = G.merge(X, on="date", how="left")
    G["realized_over_straddle"] = G.realized_cc_pts / G.implied_move
    G = G.dropna(subset=["move_used"])
    if require_straddle:
        G = G.dropna(subset=["implied_move"])
    G = G.reindex(G.move_used.abs().sort_values(ascending=False).index).head(n)
    cols = ["date", "timings", "timing_group", "direction", "categories", "verified_all", "move_metric", "move_used",
            "overnight_gap_pct", "open_to_close_pct", "close_to_close_pct", "implied_move", "realized_cc_pts",
            "realized_over_straddle", "strangle_credit", "strangle_pnl", "condor_pnl", "bfly_pnl", "description"]
    return G[cols].reset_index(drop=True)


def delta_map(period_bounds=None):
    """chain_delta_map with the realised close at expiry and a period label (2022 vs 2024-2026, ending at the cutoff)."""
    if period_bounds is None:
        period_bounds = (("2022", "2022-01-01", "2022-12-31"), ("2024-2026", "2024-01-01", str(DATA_CUTOFF.date())))
    c = read("chain_delta_map_daily.csv").copy()
    u = read("underlying_daily.csv")
    sym = {"SPXW": "SPX", "SPY": "SPY", "QQQ": "QQQ"}
    cl = u[u.symbol.isin(sym.values())].set_index(["symbol", "date"]).close
    c["settle"] = [cl.get((sym[a], b), np.nan) for a, b in zip(c.underlying, c.expiry)]
    itm = np.where(c.right == "put", c.settle < c.strike, c.settle > c.strike).astype(float)
    c["itm"] = np.where(c.settle.isna(), np.nan, itm)
    c["period"] = pd.Series(pd.NA, index=c.index, dtype="object")
    for lab, a, b in period_bounds:
        c.loc[(c.date >= a) & (c.date <= b), "period"] = lab
    c["one_day"] = (c.expiry - c.date).dt.days <= 4
    return c


def delta_table(c: pd.DataFrame, underlying="SPXW", max_err=0.02) -> pd.DataFrame:
    """Per right x target delta x period: strike distance (% of spot, straddle units), realised ITM rate.
    Rows whose listed strike missed the target delta by more than max_err are dropped."""
    d = c[(c.underlying == underlying) & c.period.notna() & c.one_day & (c.delta_error.abs() <= max_err)]
    t = d.groupby(["right", "target_delta", "period"]).agg(
        n=("strike", "size"), median_dist_pct=("dist_pct", "median"),
        median_abs_dist_im=("dist_im", lambda x: x.abs().median()), itm_rate_pct=("itm", "mean"),
        median_stored_iv=("iv", "median"))
    t["itm_rate_pct"] *= 100
    return t.reset_index()


def breach_curve(c: pd.DataFrame, underlying="SPXW", max_err=0.02,
                 bins=(0, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 4.0)) -> pd.DataFrame:
    """Realised ITM rate of next-day strikes by |distance| in straddle units, per side and period."""
    d = c[(c.underlying == underlying) & c.period.notna() & c.one_day & (c.delta_error.abs() <= max_err)].copy()
    d["dist_bucket"] = pd.cut(d.dist_im.abs(), list(bins))
    t = d.groupby(["right", "period", "dist_bucket"], observed=True).itm.agg(n="size", itm_rate_pct="mean")
    t["itm_rate_pct"] *= 100
    return t.reset_index()


def delta_for_itm(t: pd.DataFrame, target_pct: float) -> pd.DataFrame:
    """Interpolate, per side and period, the stored target delta and straddle distance whose realised ITM rate
    equals target_pct (from delta_table output). NaN if the target is outside the observed range."""
    out = []
    for (right, per), g in t.groupby(["right", "period"]):
        g = g.sort_values("itm_rate_pct")
        y = g.itm_rate_pct.values
        ok = y.min() <= target_pct <= y.max()
        out.append({"right": right, "period": per, "target_itm_pct": target_pct,
                    "stored_delta": float(np.interp(target_pct, y, g.target_delta.values)) if ok else np.nan,
                    "dist_straddles": float(np.interp(target_pct, y, g.median_abs_dist_im.values)) if ok else np.nan,
                    "dist_pct": float(np.interp(target_pct, y, g.median_dist_pct.abs().values)) if ok else np.nan})
    return pd.DataFrame(out)


def events_db(days=None) -> pd.DataFrame:
    """verification_events.csv: SPX/SPY/QQQ OHLC, gap/session/close-to-close % and SPXW structure P/L."""
    e = read("verification_events.csv")
    return e if days is None else e[e.date.isin(pd.to_datetime(list(days)))]


# ---- Mag 7 regressions and correlations, recomputed from underlying_daily.csv up to DATA_CUTOFF ----------------
# Method: split-adjusted simple close-to-close returns on NYSE sessions, kept
# only when the previous session has a close; META = FB before 2022-06-09, then META; OLS with intercept.
MAG7 = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META_STITCH", "TSLA"]
MAG7_NAMES = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA"]  # META_STITCH labelled META
CORR_SYMBOLS = MAG7_NAMES + ["SPY", "QQQ"]
# NYSE sessions with no daily bar for SPX, SPY or QQQ in the supplied files; they break the return chain.
_MISSING_SESSIONS = ("2014-11-21 2015-02-17 2022-05-19 2022-10-20 2024-01-08 2024-07-25 2025-01-09 2025-03-05 "
                     "2026-02-12 2026-02-17 2026-03-03 2026-03-11 2026-06-09 2026-07-09 2026-07-13 2026-07-14 "
                     "2026-07-15 2026-07-17 2026-07-20 2026-07-24 2026-08-03 2026-08-20").split()


@functools.lru_cache(None)
def returns() -> pd.DataFrame:
    """Daily simple returns (split-adjusted closes) on the export's NYSE session calendar, through DATA_CUTOFF."""
    u = read("underlying_daily.csv")
    g = read("gaps_daily.csv")
    sess = pd.DatetimeIndex(sorted(set(g.date) | set(pd.to_datetime(_MISSING_SESSIONS))))
    sess = sess[sess <= DATA_CUTOFF]
    px = u.pivot(index="date", columns="symbol", values="close_split_adj").reindex(sess)
    r = px.pct_change(fill_method=None)
    r["EW_MAG7"] = r[MAG7].mean(axis=1, skipna=False)
    return r


def _ols(y: pd.Series, x: pd.Series) -> dict:
    d = pd.concat([y, x], axis=1).dropna()
    y, x = d.iloc[:, 0], d.iloc[:, 1]
    b = y.cov(x) / x.var()
    a = y.mean() - b * x.mean()
    return {"n": len(d), "start": d.index.min(), "end": d.index.max(), "beta": b, "alpha_daily": a,
            "alpha_ann_252": a * 252, "corr": y.corr(x), "r2": y.corr(x) ** 2,
            "vol_ann": y.std() * np.sqrt(252), "bench_vol_ann": x.std() * np.sqrt(252)}


def mag7_beta(windows=None, benchmarks=("SPY", "SPX")) -> pd.DataFrame:
    """Each Mag 7 name and the equal-weight basket on SPY/SPX, calendar 2022 and 2024-01-01..DATA_CUTOFF
    (same columns as the export's mag7_beta.csv, plus r2)."""
    r = returns()
    if windows is None:
        windows = (("2022", "2022-01-01", "2022-12-31"), ("2024_2026", "2024-01-01", str(DATA_CUTOFF.date())))
    rows = [{"symbol": s, "benchmark": bm, "window": w, **_ols(r.loc[a:b, s], r.loc[a:b, bm])}
            for bm in benchmarks for w, a, b in windows for s in MAG7 + ["EW_MAG7"]]
    return pd.DataFrame(rows)


def pairwise_corr(first_year: int = 2018) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(pairs, by_year): correlation of each of the 21 Mag 7 pairs by calendar year (last year partial, to the
    cutoff), and each name's mean correlation with the other six plus AVG_PAIR (mean of the 21 pairs)."""
    import itertools
    r = returns().drop(columns=["META"]).rename(columns={"META_STITCH": "META"})
    names = [n.replace("_STITCH", "") for n in MAG7]
    pairs = []
    for y, g in r[r.index.year >= first_year].groupby(r.index[r.index.year >= first_year].year):
        for a, b in itertools.combinations(names, 2):
            d = g[[a, b]].dropna()
            pairs.append({"year": y, "a": a, "b": b, "corr": d[a].corr(d[b]), "n": len(d)})
    pairs = pd.DataFrame(pairs)
    rows = []
    for y, g in pairs.groupby("year"):
        for n in names:
            m = g[(g.a == n) | (g.b == n)]
            rows.append({"year": y, "symbol": n, "avg_corr_with_other_six": m["corr"].mean(), "n_pairs": len(m)})
        rows.append({"year": y, "symbol": "AVG_PAIR", "avg_corr_with_other_six": g["corr"].mean(), "n_pairs": len(g)})
    return pairs, pd.DataFrame(rows)


def _display_returns(r: pd.DataFrame | None = None) -> pd.DataFrame:
    """Daily price returns with META_STITCH labelled META (FB before 2022-06-09, then META)."""
    if r is None:
        r = returns()
    if "META_STITCH" in r.columns:
        r = r.drop(columns=["META"], errors="ignore").rename(columns={"META_STITCH": "META"})
    return r


def corr_matrix(start: str = "2024-01-01", end: str | None = None,
                symbols: list[str] | None = None, r: pd.DataFrame | None = None) -> pd.DataFrame:
    """Pearson correlation of daily simple (price) returns, pairwise complete, start..end inclusive.

    Same method as the ch.23 verification and as pairwise_corr() within a calendar year: split-adjusted
    close-to-close returns on the export's NYSE session calendar. Default symbols are the Mag 7 plus SPY
    and QQQ (omitted if a column is absent). Pass `r` to use a prepared returns frame (tests).
    """
    r = _display_returns(r)
    if end is None:
        end = str(DATA_CUTOFF.date())
    symbols = list(symbols or [s for s in CORR_SYMBOLS if s in r.columns])
    return r.loc[start:end, symbols].corr()


def corr_summary(mat: pd.DataFrame, n: int | None = None) -> dict:
    """Average off-diagonal Mag 7 pairwise correlation, and the seven names' average correlation with SPY."""
    names = [s for s in MAG7_NAMES if s in mat.index and s in mat.columns]
    sub = mat.loc[names, names]
    iu = np.triu_indices(len(names), 1)
    out = {"avg_pairwise": float(sub.values[iu].mean()) if len(names) >= 2 else float("nan"),
           "n_pairs": int(len(names) * (len(names) - 1) / 2),
           "avg_vs_spy": float(mat.loc[names, "SPY"].mean()) if "SPY" in mat.columns else float("nan"),
           "avg_vs_qqq": float(mat.loc[names, "QQQ"].mean()) if "QQQ" in mat.columns else float("nan")}
    if n is not None:
        out["n"] = int(n)
    return out


def mag7_corr_windows() -> list[tuple[str, str, str]]:
    """(period key, start, end) for the ch.23 matrices: pooled 2024-01-01..DATA_CUTOFF and each calendar year."""
    end = str(DATA_CUTOFF.date())
    return [("2024_2026", "2024-01-01", end),
            ("2024", "2024-01-01", "2024-12-31"),
            ("2025", "2025-01-01", "2025-12-31"),
            ("2026", "2026-01-01", end)]


def mag7_corr_matrices(r: pd.DataFrame | None = None) -> dict[str, dict]:
    """Correlation matrices and summaries for the four ch.23 windows.

    Each value is a dict with `matrix` (DataFrame), `n` (sessions with a complete return for every
    requested symbol), `avg_pairwise` (mean of the 21 Mag 7 off-diagonal pairs), `avg_vs_spy`,
    `avg_vs_qqq`, `start`, `end`, and `last` (last session used). Yearly `avg_pairwise` matches
    pairwise_corr(); the pooled 2024–2026 figure is the correlation of the stacked daily returns,
    not an average of the yearly coefficients.
    """
    r = _display_returns(r)
    symbols = [s for s in CORR_SYMBOLS if s in r.columns]
    out = {}
    for key, start, end in mag7_corr_windows():
        w = r.loc[start:end, symbols]
        mat = w.corr()
        used = w.dropna()
        out[key] = {"matrix": mat, "start": start, "end": end,
                    "last": (str(used.index.max().date()) if len(used) else end),
                    **corr_summary(mat, n=len(used))}
    return out


def corr_matrices_long(periods: dict[str, dict] | None = None) -> pd.DataFrame:
    """Tidy (period, a, b, corr) table of the Mag 7 / SPY / QQQ matrices; correlations only, no prices."""
    if periods is None:
        periods = mag7_corr_matrices()
    rows = [{"period": key, "a": a, "b": b, "corr": float(p["matrix"].loc[a, b])}
            for key, p in periods.items() for a in p["matrix"].index for b in p["matrix"].columns]
    return pd.DataFrame(rows)
