"""Helpers for the chapter notebooks in notebooks/chapters/ (one notebook per book chapter).

The chapter notebooks reuse the figure scripts in this folder instead of copying their code:
``figure("fig5-11_treasury_10y_yield")`` runs the script, which draws the figure inline and writes
figures/out/. Everything else here is small glue: public data loaders that fail soft when offline, and a
loader for option-chain files you supply yourself (not distributed) that prints SKIPPED when they are absent.
"""
from __future__ import annotations

import json
import pathlib
import runpy

import numpy as np
import pandas as pd

import common
from common import FIG, OUT, OWN_DATA, YAHOO, cboe, yahoo

SCRIPTS = pathlib.Path(__file__).resolve().parent
REPO = FIG.parent
PUBLIC = FIG / "data" / "public"


def figure(stem: str) -> None:
    """Run figures/scripts/<stem>.py: draws the figure inline and saves out/<stem>.png|svg."""
    try:
        runpy.run_path(str(SCRIPTS / f"{stem}.py"), run_name="__main__")
    except Exception as e:  # offline, missing data: keep the notebook running
        print(f"SKIPPED {stem}: {type(e).__name__}: {e}")


def stats(fig_id: str) -> dict:
    """Numbers a figure recorded in out/figure_stats.json (run the figure first)."""
    f = OUT / "figure_stats.json"
    return json.loads(f.read_text()).get(fig_id, {}) if f.exists() else {}


def yahoo_any(ticker: str, start: str = "1993-01-01") -> pd.DataFrame | None:
    """Daily Yahoo bars for any ticker via the shared cache; None (with a note) if unavailable."""
    YAHOO.setdefault(ticker, start)
    try:
        return yahoo(ticker)
    except Exception as e:
        print(f"SKIPPED {ticker}: {type(e).__name__}: {e}")
        return None


def closes(tickers, start: str = "1993-01-01", col: str = "Adj Close") -> pd.DataFrame:
    """One column per ticker that could be loaded."""
    out = {}
    for t in tickers:
        d = yahoo_any(t, start)
        if d is not None:
            out[t] = d[col]
    return pd.DataFrame(out)


def cboe_safe(sym: str) -> pd.DataFrame | None:
    try:
        return cboe(sym)
    except Exception as e:
        print(f"SKIPPED Cboe {sym}: {type(e).__name__}: {e}")
        return None


def beta(asset: pd.Series, market: pd.Series) -> float:
    d = pd.concat([asset.pct_change(), market.pct_change()], axis=1).dropna()
    return float(d.iloc[:, 0].cov(d.iloc[:, 1]) / d.iloc[:, 1].var())


def own_data_csv(name: str, parse_dates=("date",)) -> pd.DataFrame | None:
    """Load a CSV you supplied in figures/data/own/ (or HANDBOOK_OWN_DATA_DIR); a SKIPPED note and None when absent."""
    f = OWN_DATA / name
    if f.exists():
        df = pd.read_csv(f)
        for c in parse_dates:
            if c in df.columns:
                df[c] = pd.to_datetime(df[c])
        return df
    print(f"SKIPPED: requires your own data file {name} in {OWN_DATA}. Public-data sections still run.")
    return None


def tariff_events() -> pd.DataFrame:
    return pd.read_csv(PUBLIC / "tariff_events.csv", parse_dates=["date", "effective_trading_day"])


def presidential_events() -> pd.DataFrame:
    """Public list of market-moving presidential statements (figures/data/public/presidential_events.csv):
    one row per statement with a source URL; `date` is the session that could first react; `verified` bool."""
    e = pd.read_csv(PUBLIC / "presidential_events.csv", parse_dates=["date"], dtype={"statement_time_et": str})
    e["verified"] = e.verified.astype(str).str.lower().eq("true")
    return e


def annualized(total_return: float, years: float) -> float:
    return (1 + total_return) ** (1 / years) - 1


def regimes(px: pd.Series, vix: pd.Series, sma: int = 200) -> pd.DataFrame:
    """Trend regime (close vs 200-day SMA, known at the prior close) and volatility regime
    (VIX terciles, thresholds fixed over the full sample) for every day. Never pooled downstream."""
    d = pd.DataFrame({"px": px, "vix": vix}).dropna()
    d["sma"] = d.px.rolling(sma).mean()
    d["trend"] = np.where(d.px.shift(1) > d.sma.shift(1), "bull (above 200d)", "bear (below 200d)")
    q = d.vix.shift(1).quantile([1 / 3, 2 / 3]).values
    d["vol"] = pd.cut(d.vix.shift(1), [-np.inf, q[0], q[1], np.inf], labels=["low VIX", "mid VIX", "high VIX"])
    return d.dropna(subset=["sma", "vol"])


__all__ = ["figure", "stats", "yahoo_any", "closes", "cboe_safe", "beta", "own_data_csv", "tariff_events", "presidential_events",
           "annualized", "regimes", "REPO", "PUBLIC", "common"]
