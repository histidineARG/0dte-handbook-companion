"""Public daily equity and index prices for fig22-01, fig22-04, fig23-03 and fig23-04.

Sources: Yahoo Finance via yfinance (cached in figures/data/cache/), with a Stooq
daily-CSV fallback if Yahoo is unavailable. Event lists are the committed public CSVs
in figures/data/public/. No private-export import or path.

Method (same definitions as the book figures, on the public session calendar):
* Price returns: split-adjusted close-to-close (Yahoo/Stooq Close, not dividend-adjusted
  Adj Close). META is Yahoo's META series, which already continues the FB history through
  the June 2022 ticker change.
* Gaps: overnight = open / prior close − 1; open-to-close = close / open − 1;
  close-to-close = close / prior close − 1; range = (high − low) / open. SPX is Yahoo
  ^GSPC (Stooq ^spx).
* Correlations and OLS betas use pairwise-complete observations and an intercept.
* DATA_CUTOFF defaults to 2026-10-31 (override HANDBOOK_DATA_CUTOFF or FIG_END); the
  last NYSE session on or before the cutoff is 2026-10-30 with the default.
"""
from __future__ import annotations

import functools
import io
import os
import urllib.request

import numpy as np
import pandas as pd
from common import CACHE, FIG, YAHOO, _covers_end, _download_yahoo, _fname, _log, yahoo

PUBLIC = FIG / "data" / "public"
DATA_CUTOFF = pd.Timestamp(os.environ.get("HANDBOOK_DATA_CUTOFF") or os.environ.get("FIG_END") or "2026-10-31")
# If only FIG_END=2026-10-30 is set, treat it as last session (inclusive).
if DATA_CUTOFF == pd.Timestamp("2026-10-30"):
    DATA_CUTOFF = pd.Timestamp("2026-10-31")

MAG7_NAMES = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA"]
CORR_SYMBOLS = MAG7_NAMES + ["SPY", "QQQ"]
EQUITY_START = "2015-01-01"  # covers a 252-session window before 2018-01 month-end
TICKERS = {  # display symbol -> Yahoo ticker
    "AAPL": "AAPL", "MSFT": "MSFT", "NVDA": "NVDA", "AMZN": "AMZN",
    "GOOGL": "GOOGL", "META": "META", "TSLA": "TSLA",
    "SPY": "SPY", "QQQ": "QQQ", "SPX": "^GSPC",
}
STOOQ = {
    "AAPL": "aapl.us", "MSFT": "msft.us", "NVDA": "nvda.us", "AMZN": "amzn.us",
    "GOOGL": "googl.us", "META": "meta.us", "TSLA": "tsla.us",
    "SPY": "spy.us", "QQQ": "qqq.us", "SPX": "^spx",
}
PRES_START = pd.Timestamp("2018-01-01")
TARIFF_GAPS_START = pd.Timestamp("2018-01-01")
PRES_OFF = {"pre_open", "after_close", "weekend"}
PRES_PERIODS = ["2018-2020", "2021-2024", "2025-2026"]


def _ensure_yahoo_start(yahoo_ticker: str, start: str) -> None:
    """Register an earlier start and re-download if the cache does not reach it."""
    prev = YAHOO.get(yahoo_ticker)
    if prev is None or pd.Timestamp(prev) > pd.Timestamp(start):
        YAHOO[yahoo_ticker] = start
    f = _fname(yahoo_ticker)
    need = pd.Timestamp(YAHOO[yahoo_ticker]) + pd.Timedelta(days=7)  # allow weekend/holiday
    if f.exists():
        first = pd.to_datetime(pd.read_csv(f, usecols=["Date"])["Date"]).min()
        if first <= need and _covers_end(f, "Date"):
            return
    _download_yahoo(yahoo_ticker)


def _stooq_download(symbol: str) -> pd.DataFrame:
    code = STOOQ[symbol]
    url = f"https://stooq.com/q/d/l/?s={code}&i=d"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    raw = urllib.request.urlopen(req, timeout=60).read()
    df = pd.read_csv(io.BytesIO(raw), parse_dates=["Date"])
    if df.empty or "Close" not in df.columns:
        raise RuntimeError(f"Stooq returned no rows for {symbol} ({code})")
    df = df.set_index("Date").sort_index()
    return df


@functools.lru_cache(None)
def daily(symbol: str) -> pd.DataFrame:
    """OHLC for a display symbol (SPX, SPY, Mag 7, …), sliced to DATA_CUTOFF.

    Prefers Yahoo (shared cache). Stooq is used only if Yahoo fails.
    """
    if symbol not in TICKERS:
        raise KeyError(f"unknown symbol {symbol}")
    yt = TICKERS[symbol]
    try:
        _ensure_yahoo_start(yt, EQUITY_START)
        df = yahoo(yt)
        src = "Yahoo Finance via yfinance"
    except Exception as exc:
        print(f"Yahoo failed for {symbol} ({yt}): {type(exc).__name__}: {exc}; trying Stooq")
        df = _stooq_download(symbol)
        f = CACHE / f"{symbol}_stooq_daily.csv"
        df.to_csv(f)
        _log(f"{symbol}_stooq", df, f"Stooq ({STOOQ[symbol]})")
        src = "Stooq"
    df = df.loc[:DATA_CUTOFF].copy()
    # Normalise column names; require Close and (for gaps) Open/High/Low.
    df.columns = [str(c).title() if str(c).lower() in {"open", "high", "low", "close", "adj close", "volume"} else c
                  for c in df.columns]
    if "Close" not in df.columns:
        raise RuntimeError(f"{symbol}: no Close column from {src}")
    return df


def available(*_names: str) -> bool:
    """True when the public daily series needed by the four figures can be loaded."""
    missing = []
    for sym in ("SPX", "SPY", "QQQ", *MAG7_NAMES):
        try:
            d = daily(sym)
            if d.empty or d.index.max() < pd.Timestamp("2024-01-02"):
                missing.append(sym)
        except Exception as exc:
            print(f"SKIPPED: public daily bars for {sym}: {type(exc).__name__}: {exc}")
            missing.append(sym)
    if missing:
        print(f"SKIPPED: public daily prices unavailable for {', '.join(missing)}")
    return not missing


def last_session() -> pd.Timestamp:
    """Last SPX session on or before DATA_CUTOFF in the public series."""
    return daily("SPX").index.max()


def tariff_events() -> pd.DataFrame:
    return pd.read_csv(PUBLIC / "tariff_events.csv", parse_dates=["date", "effective_trading_day"])


def presidential_events() -> pd.DataFrame:
    e = pd.read_csv(PUBLIC / "presidential_events.csv", parse_dates=["date"], dtype={"statement_time_et": str})
    e["verified"] = e.verified.astype(str).str.lower().eq("true")
    return e


def bars(symbol: str) -> pd.DataFrame:
    """Daily OHLC plus gap / session / close-to-close percentages for one symbol."""
    d = daily(symbol)
    out = pd.DataFrame({
        "date": d.index,
        "symbol": symbol,
        "open": d["Open"].to_numpy(),
        "high": d["High"].to_numpy() if "High" in d.columns else np.nan,
        "low": d["Low"].to_numpy() if "Low" in d.columns else np.nan,
        "close": d["Close"].to_numpy(),
    }).set_index("date").sort_index()
    prev = out["close"].shift(1)
    out["overnight_gap_pct"] = (out["open"] / prev - 1) * 100
    out["open_to_close_pct"] = (out["close"] / out["open"] - 1) * 100
    out["close_to_close_pct"] = (out["close"] / prev - 1) * 100
    out["hl_open_pct"] = (out["high"] - out["low"]) / out["open"] * 100
    out["abs_gap"] = out["overnight_gap_pct"].abs()
    out["abs_oc"] = out["open_to_close_pct"].abs()
    out["abs_cc"] = out["close_to_close_pct"].abs()
    return out.reset_index()


def gaps_with_events() -> pd.DataFrame:
    """SPX daily gaps from 2018-01-01 through the cutoff, joined to the public tariff event list."""
    ev = tariff_events()
    ev = ev[ev.effective_trading_day <= DATA_CUTOFF].drop_duplicates("effective_trading_day")
    ev = ev.set_index("effective_trading_day")
    g = bars("SPX")
    g = g[(g.date >= TARIFF_GAPS_START) & (g.date <= DATA_CUTOFF)].join(
        ev[["timing", "direction", "status"]], on="date")
    g["event"] = g.timing.notna()
    return g.reset_index(drop=True)


def pres_period(d: pd.Timestamp) -> str:
    return "2018-2020" if d.year <= 2020 else ("2021-2024" if d.year <= 2024 else "2025-2026")


def pres_sessions(verified_only: bool = False) -> pd.DataFrame:
    """One row per reaction session of the presidential-statement list (non_presidential rows dropped)."""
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
                     "categories": "|".join(sorted(set(x.category))),
                     "channels": "|".join(sorted(set(x.channel))),
                     "verified_all": bool(x.verified.all()), "verified_any": bool(x.verified.any())})
    s = pd.DataFrame(rows)
    s = s[(s.date >= PRES_START) & (s.date <= DATA_CUTOFF)].reset_index(drop=True)
    s["period"] = s.date.map(pres_period)
    return s


def pres_excluded_dates() -> set:
    ev = presidential_events()
    return set(ev[ev.channel == "non_presidential"].date)


def pres_bars(symbols=("SPX", "SPY", "QQQ")) -> pd.DataFrame:
    parts = []
    for sym in symbols:
        g = bars(sym)
        g = g[(g.date >= PRES_START) & (g.date <= DATA_CUTOFF)].copy()
        g["period"] = g.date.map(pres_period)
        parts.append(g)
    return pd.concat(parts, ignore_index=True)


def _dstats(x: pd.Series) -> dict:
    x = x.dropna()
    if not len(x):
        return {"n": 0}
    return {"n": len(x), "mean": x.mean(), "median": x.median(), "p90": x.quantile(0.9),
            "gt1": (x > 1).mean() * 100, "gt2": (x > 2).mean() * 100, "small_n": len(x) < 10}


def pres_moves(s: pd.DataFrame | None = None, symbols=("SPX", "SPY", "QQQ")) -> pd.DataFrame:
    """Move size (%) on event sessions vs the non-event baseline, per symbol and period (incl. 'all')."""
    s = pres_sessions() if s is None else s
    evd = set(s.date)
    base_out = evd | pres_excluded_dates()
    g = pres_bars(symbols)
    rows = []
    for sym in symbols:
        G = g[g.symbol == sym]
        base = G[~G.date.isin(base_out)]
        off = G[G.date.isin(set(s[s.any_off].date))]
        intr = G[G.date.isin(set(s[s.any_intraday].date))]
        groups = [("off_hours_events", "abs_gap", off), ("non_event", "abs_gap", base),
                  ("intraday_events", "abs_oc", intr), ("non_event", "abs_oc", base),
                  ("intraday_events", "hl_open_pct", intr), ("non_event", "hl_open_pct", base),
                  ("all_events", "abs_cc", G[G.date.isin(evd)]), ("non_event", "abs_cc", base)]
        for per in ["all", *PRES_PERIODS]:
            for grp, met, D in groups:
                DD = D if per == "all" else D[D.period == per]
                rows.append({"symbol": sym, "period": per, "group": grp, "metric": met, **_dstats(DD[met])})
    return pd.DataFrame(rows)


@functools.lru_cache(None)
def closes() -> pd.DataFrame:
    """Split-adjusted closes for the Mag 7, SPY and QQQ, public session calendar, through the cutoff."""
    cols = {}
    for sym in CORR_SYMBOLS:
        cols[sym] = daily(sym)["Close"]
    px = pd.DataFrame(cols).sort_index()
    return px.loc[:DATA_CUTOFF]


@functools.lru_cache(None)
def returns() -> pd.DataFrame:
    """Daily simple price returns (split-adjusted closes) on the public session calendar."""
    r = closes().pct_change(fill_method=None)
    r["EW_MAG7"] = r[MAG7_NAMES].mean(axis=1, skipna=False)
    return r


def _ols(y: pd.Series, x: pd.Series) -> dict:
    d = pd.concat([y, x], axis=1).dropna()
    y, x = d.iloc[:, 0], d.iloc[:, 1]
    b = y.cov(x) / x.var()
    a = y.mean() - b * x.mean()
    return {"n": len(d), "start": d.index.min(), "end": d.index.max(), "beta": b, "alpha_daily": a,
            "alpha_ann_252": a * 252, "corr": y.corr(x), "r2": y.corr(x) ** 2,
            "vol_ann": y.std() * np.sqrt(252), "bench_vol_ann": x.std() * np.sqrt(252)}


def mag7_beta(windows=None, benchmarks=("SPY",)) -> pd.DataFrame:
    """Each Mag 7 name and the equal-weight basket on SPY (and optional extra benchmarks)."""
    r = returns()
    if windows is None:
        windows = (("2022", "2022-01-01", "2022-12-31"),
                   ("2024_2026", "2024-01-01", str(DATA_CUTOFF.date())))
    rows = [{"symbol": s, "benchmark": bm, "window": w, **_ols(r.loc[a:b, s], r.loc[a:b, bm])}
            for bm in benchmarks for w, a, b in windows for s in MAG7_NAMES + ["EW_MAG7"]]
    return pd.DataFrame(rows)


def pairwise_corr(first_year: int = 2018) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(pairs, by_year): 21 Mag 7 pair correlations by calendar year, plus AVG_PAIR."""
    import itertools
    r = returns()
    names = list(MAG7_NAMES)
    pairs = []
    sample = r[r.index.year >= first_year]
    for y, g in sample.groupby(sample.index.year):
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


def corr_matrix(start: str = "2024-01-01", end: str | None = None,
                symbols: list[str] | None = None, r: pd.DataFrame | None = None) -> pd.DataFrame:
    """Pearson correlation of daily simple (price) returns, pairwise complete, start..end inclusive."""
    if r is None:
        r = returns()
    if end is None:
        end = str(DATA_CUTOFF.date())
    symbols = list(symbols or [s for s in CORR_SYMBOLS if s in r.columns])
    return r.loc[start:end, symbols].corr()


def corr_summary(mat: pd.DataFrame, n: int | None = None) -> dict:
    """Average off-diagonal Mag 7 pairwise correlation, and the seven names' average vs SPY."""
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
    end = str(DATA_CUTOFF.date())
    return [("2024_2026", "2024-01-01", end),
            ("2024", "2024-01-01", "2024-12-31"),
            ("2025", "2025-01-01", "2025-12-31"),
            ("2026", "2026-01-01", end)]


def mag7_corr_matrices(r: pd.DataFrame | None = None) -> dict[str, dict]:
    """Correlation matrices and summaries for the four ch.23 windows."""
    if r is None:
        r = returns()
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
    """Tidy (period, a, b, corr) table; correlations only, no prices."""
    if periods is None:
        periods = mag7_corr_matrices()
    rows = [{"period": key, "a": a, "b": b, "corr": float(p["matrix"].loc[a, b])}
            for key, p in periods.items() for a in p["matrix"].index for b in p["matrix"].columns]
    return pd.DataFrame(rows)


def rolling_beta_monthend(window: int = 252, first: str = "2018-01-01") -> pd.DataFrame:
    """Trailing `window`-session OLS beta of each Mag 7 name on SPY, sampled at month-end."""
    r = returns()
    month_ends = r.index.to_series().groupby(r.index.to_period("M")).max()
    month_ends = month_ends[(month_ends >= pd.Timestamp(first)) & (month_ends <= DATA_CUTOFF)]
    rows = []
    for end in month_ends:
        i = r.index.get_loc(end)
        if isinstance(i, slice):
            i = i.stop - 1
        start_i = i - window + 1
        if start_i < 0:
            continue
        w = r.iloc[start_i:i + 1]
        for sym in MAG7_NAMES:
            d = w[[sym, "SPY"]].dropna()
            if len(d) < window * 0.9:
                continue
            o = _ols(d[sym], d["SPY"])
            rows.append({"date": end, "symbol": sym, "beta_252": o["beta"], "r2_252": o["r2"],
                         "n": o["n"], "window_start": o["start"], "window_end": o["end"]})
    return pd.DataFrame(rows)
