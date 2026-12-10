"""Shared helpers for every figure of *The 0DTE Options Handbook* (one module).

Sections: data sources (public downloads, cached) · print style · derived analysis series and
figure_stats.json · plotting helpers used by several figures · own-data hook.

* Data: Yahoo Finance via yfinance (SPY, QQQ, ^GSPC, TSLA, NVDA, ^TNX), Cboe index CSVs
  (VIX, VIX9D, VIX1D). Raw downloads are cached in figures/data/cache/ (git-ignored).
  Everything is cut at END = $FIG_END (default 2026-10-30); FIG_REFRESH=1 forces a re-download.
* Style: 6x9 in KDP trim, 4.8 in wide, grayscale only; 300-dpi PNG + SVG in figures/out/.
* Numbers shown in figures are recorded in figures/out/figure_stats.json for checking the text.
* Figures labelled MODEL use a stated model (e.g. Black-Scholes), not observed prices.
"""
from __future__ import annotations
import datetime as dt
import functools
import json
import os
import pathlib
import sys
import urllib.request

import matplotlib
if "ipykernel" not in sys.modules:      # scripts / CI: headless; notebooks keep the inline backend
    matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.patches as mp
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter, PercentFormatter
from scipy.stats import norm
from scipy.stats import norm as N

FIG = pathlib.Path(__file__).resolve().parents[1]      # figures/


# ========================================================================================
# DATA SOURCES
# ========================================================================================
# Public market data used by the figure scripts, downloaded once and cached in
# figures/data/cache/ (gitignored).
# 
# Sources
#   * Yahoo Finance via yfinance: daily unadjusted OHLC, Adj Close and Dividends for
#     SPY, QQQ, ^GSPC, TSLA, NVDA, and ^TNX (Cboe 10-year Treasury yield index, in %).
#   * Cboe Global Indices daily history CSVs: VIX, VIX9D, VIX1D
#     https://cdn.cboe.com/api/global/us_indices/daily_prices/<SYM>_History.csv
# 
# Every loader returns data sliced to END (inclusive). END defaults to 2026-10-30, the last
# trading day used by the 2026 edition; override with the environment variable
# FIG_END=YYYY-MM-DD. Set FIG_REFRESH=1 to force a fresh download.
CACHE = FIG / "data" / "cache"
CACHE.mkdir(parents=True, exist_ok=True)
END = os.environ.get("FIG_END", "2026-10-30")
REFRESH = os.environ.get("FIG_REFRESH", "0") == "1"

YAHOO = {  # ticker: first date requested
    "SPY": "1993-01-01", "QQQ": "1999-03-01", "^GSPC": "1990-01-01",
    "TSLA": "2010-06-01", "NVDA": "1999-01-01", "^TNX": "1962-01-01", "^IRX": "2000-01-01",
}
CBOE = ["VIX", "VIX9D", "VIX1D"]
CBOE_URL = "https://cdn.cboe.com/api/global/us_indices/daily_prices/{}_History.csv"


def _fname(ticker: str) -> pathlib.Path:
    return CACHE / f"{ticker.replace('^', '')}_daily.csv"


def _log(name: str, df: pd.DataFrame, src: str) -> None:
    meta_f = CACHE / "DOWNLOADS.json"
    meta = json.loads(meta_f.read_text()) if meta_f.exists() else {}
    meta[name] = {"source": src, "downloaded_at": dt.datetime.now().isoformat(timespec="seconds"),
                  "first": str(df.index.min().date()), "last": str(df.index.max().date()), "rows": len(df)}
    meta_f.write_text(json.dumps(meta, indent=1))


def _download_yahoo(ticker: str) -> None:
    import yfinance as yf
    end = (pd.Timestamp(END) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")  # yfinance end is exclusive
    df = yf.download(ticker, start=YAHOO[ticker], end=end, auto_adjust=False,
                     actions=True, progress=False)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    if df.empty:
        raise RuntimeError(f"yfinance returned no rows for {ticker}")
    df.index.name = "Date"
    df.to_csv(_fname(ticker))
    _log(ticker, df, "Yahoo Finance via yfinance")


def _covers_end(f: pathlib.Path, date_col: str, fmt: str | None = None) -> bool:
    if not f.exists():
        return False
    d = pd.read_csv(f, usecols=[date_col])[date_col]
    last = pd.to_datetime(d, format=fmt).max()
    # accept if the cache reaches END or is less than 4 calendar days short (weekend/holiday)
    return last >= pd.Timestamp(END) - pd.Timedelta(days=4)


def yahoo(ticker: str) -> pd.DataFrame:
    """Daily bars for a Yahoo ticker, index = Date, sliced to END."""
    f = _fname(ticker)
    if REFRESH or not _covers_end(f, "Date"):
        _download_yahoo(ticker)
    df = pd.read_csv(f, index_col=0, parse_dates=True).sort_index()
    return df.loc[:END]


def cboe(sym: str) -> pd.DataFrame:
    """Cboe index history (Open/High/Low/Close), index = Date, sliced to END."""
    f = CACHE / f"{sym}_History.csv"
    if REFRESH or not _covers_end(f, "DATE", "%m/%d/%Y"):
        req = urllib.request.Request(CBOE_URL.format(sym), headers={"User-Agent": "Mozilla/5.0"})
        f.write_bytes(urllib.request.urlopen(req, timeout=60).read())
        _log(sym, _read_cboe(f), CBOE_URL.format(sym))
    return _read_cboe(f).loc[:END]


def _read_cboe(f: pathlib.Path) -> pd.DataFrame:
    d = pd.read_csv(f)
    d["DATE"] = pd.to_datetime(d["DATE"], format="%m/%d/%Y")
    d = d.set_index("DATE").sort_index()
    d.columns = [c.title() for c in d.columns]
    d.index.name = "Date"
    return d


def prefetch() -> None:
    """Download everything once (build_all.py calls this first)."""
    for t in YAHOO:
        yahoo(t)
    for s in CBOE:
        cboe(s)




# ========================================================================================
# PRINT STYLE
# ========================================================================================
# Shared print style for every figure.
# 
# * Trim 6 x 9 in paperback: the text block is ~4.5-4.8 in wide, so figures are drawn at
#   4.8 in wide (FULL) and placed at 4.4-4.8 in in the manuscript.
# * Grayscale-safe: black / greys plus line styles, markers and hatching; no meaning is
#   carried by hue alone, so the KDP black-and-white interior prints correctly.
# * Output: 300 dpi PNG (for Word/KDP) and SVG (vector master) in figures/out/.
OUT = FIG / "out"
OUT.mkdir(exist_ok=True)

FULL = 4.8          # inches, full text width
H = 3.0             # default height
TALL = 3.6
INK, D1, D2, D3 = "black", "0.35", "0.6", "0.82"   # ink levels
LS = ["-", "--", ":", "-."]
HATCH = ["", "////", "....", "xxxx"]

plt.rcParams.update({
    "font.family": "DejaVu Serif", "font.size": 8, "axes.titlesize": 9, "axes.labelsize": 8,
    "legend.fontsize": 7, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "axes.prop_cycle": matplotlib.cycler(color=[INK, D1, D2]),
    "figure.dpi": 100, "savefig.dpi": 300, "lines.linewidth": 0.9,
    "legend.frameon": False, "axes.titleweight": "normal",
    "svg.hashsalt": "0dte-handbook", "path.simplify": True,
    "text.parse_math": False,   # "$50" must print as a dollar amount, not math
})


def pct_fmt(ax, axis: str = "y", decimals: int = 0) -> None:
    """Format an axis whose data are already in percent (e.g. 12.5 -> '12.5%')."""
    f = PercentFormatter(xmax=100, decimals=decimals)
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(f)


def dollar_fmt(ax, axis: str = "y") -> None:
    f = FuncFormatter(lambda v, _: f"${v:,.0f}" if v >= 0 else f"−${-v:,.0f}")
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(f)


def new(w: float = FULL, h: float = H, **kw):
    return plt.subplots(figsize=(w, h), **kw)


def save(fig, stem: str, source: str | None = None, tight: bool = True) -> None:
    """Add the source line, then write out/<stem>.png (300 dpi) and out/<stem>.svg.

    tight=False leaves the axes where the caller placed them (use with GridSpec layouts
    that a shared colorbar would break under tight_layout).
    """
    if source:
        fig.text(0.01, 0.005, source, fontsize=5.5, color=D1, ha="left", va="bottom", wrap=True)
        if tight:
            fig.tight_layout(rect=(0, 0.035, 1, 1))
    elif tight:
        fig.tight_layout()
    png = OUT / f"{stem}.png"
    fig.savefig(png, dpi=300, facecolor="white")
    fig.savefig(OUT / f"{stem}.svg", facecolor="white", metadata={"Date": None})
    if "ipykernel" not in sys.modules:
        plt.close(fig)        # in notebooks the inline backend shows it, then closes
    print("saved", png.name)   # returns None so a notebook cell does not echo a path


# ========================================================================================
# ANALYSIS + figure_stats.json
# ========================================================================================
# Derived series shared by several figure scripts. All inputs come from the DATA SOURCES
# section above.
STATS_FILE = OUT / "figure_stats.json"


def record(fig_id: str, **values) -> None:
    """Store the numbers a figure shows so the manuscript text can be checked against them."""
    d = json.loads(STATS_FILE.read_text()) if STATS_FILE.exists() else {}
    clean = {}
    for k, v in values.items():
        if isinstance(v, (np.floating, float)):
            v = round(float(v), 4)
        elif isinstance(v, (np.integer,)):
            v = int(v)
        clean[k] = v
    d[fig_id] = clean
    STATS_FILE.write_text(json.dumps(d, indent=1, sort_keys=True, default=str))


# ---------------------------------------------------------------- SPY daily
@functools.lru_cache(None)
def spy_returns() -> pd.DataFrame:
    """Daily SPY returns in percent.
    daily     = total-return close-to-close (Adj Close)
    intraday  = Close / Open - 1 (same session)
    overnight = gap from prior close to the open, total-return basis
    swing     = (High - Low) / Open"""
    s = yahoo("SPY")
    out = pd.DataFrame(index=s.index)
    out["daily"] = s["Adj Close"].pct_change() * 100
    out["intraday"] = (s["Close"] / s["Open"] - 1) * 100
    out["overnight"] = ((1 + out.daily / 100) / (1 + out.intraday / 100) - 1) * 100
    out["swing"] = (s["High"] - s["Low"]) / s["Open"] * 100
    out["close_chg"] = s["Close"].diff()
    out["open"], out["close"], out["adj"] = s["Open"], s["Close"], s["Adj Close"]
    vix = cboe("VIX")
    out["vix_prev_close"] = vix["Close"].shift(1).reindex(out.index)
    out["vix_open"] = vix["Open"].reindex(out.index)
    out["vix_close"] = vix["Close"].reindex(out.index)
    out["em_daily"] = out.vix_prev_close / np.sqrt(252)   # book formula, % of price
    out["em_intra"] = out.vix_open / np.sqrt(252)
    return out.iloc[1:]


def max_drawdown(px: pd.Series) -> float:
    """Largest peak-to-trough decline in percent (negative number)."""
    return float((px / px.cummax() - 1).min() * 100)


@functools.lru_cache(None)
def ten_year_yield() -> pd.Series:
    return yahoo("^TNX")["Close"].dropna()


def yearly_table(ticker: str = "SPY") -> pd.DataFrame:
    """Calendar-year total return, average 10-year yield, Sharpe ratio, max drawdown.
    Method of the 1st edition: Sharpe = (annual return - mean 10y yield) / annualised
    stdev of daily returns. The first year runs from the first close."""
    px = yahoo(ticker)["Adj Close"].dropna()
    tnx = ten_year_yield()
    rows = {}
    for y, g in px.groupby(px.index.year):
        prev = px.loc[:f"{y-1}-12-31"]
        base = prev.iloc[-1] if len(prev) else g.iloc[0]
        ret = (g.iloc[-1] / base - 1) * 100
        dr = pd.concat([pd.Series([base]), g]).pct_change().dropna() * 100
        rf = tnx.loc[str(y)].mean()
        vol = dr.std() * np.sqrt(252)
        rows[y] = {"ret": ret, "rf": rf, "vol": vol, "sharpe": (ret - rf) / vol,
                   "mdd": max_drawdown(pd.concat([pd.Series([base]), g])), "days": len(g)}
    return pd.DataFrame(rows).T


def monthly_returns(ticker: str = "SPY") -> pd.Series:
    px = yahoo(ticker)["Adj Close"].dropna()
    m = px.resample("ME").last()
    return (m.pct_change() * 100).dropna()


def ytd_label() -> str:
    e = pd.Timestamp(END)
    return f"{e.year} = YTD through {e.strftime('%b %-d')}"


# ---------------------------------------------------------------- QQQ vs SPY
def qqq_vs_spy() -> pd.DataFrame:
    """Per calendar year 1999.. : returns, Sharpe, max drawdown, beta and alpha of QQQ vs SPY.
    beta = cov(daily QQQ, daily SPY)/var(daily SPY) within the year;
    alpha = Rq - [Rf + beta (Rspy - Rf)], Rf = mean 10-year yield (1st-edition formula)."""
    q, s = yearly_table("QQQ"), yearly_table("SPY")
    pq = yahoo("QQQ")["Adj Close"].pct_change()
    ps = yahoo("SPY")["Adj Close"].pct_change()
    d = pd.concat([pq, ps], axis=1, keys=["q", "s"]).dropna()
    beta = d.groupby(d.index.year).apply(lambda g: g.q.cov(g.s) / g.s.var())
    t = pd.DataFrame({"spy_ret": s.ret, "qqq_ret": q.ret, "spy_sharpe": s.sharpe,
                      "qqq_sharpe": q.sharpe, "spy_mdd": s.mdd, "qqq_mdd": q.mdd,
                      "rf": s.rf, "beta": beta}).dropna()
    t["alpha"] = t.qqq_ret - (t.rf + t.beta * (t.spy_ret - t.rf))
    t.index = t.index.astype(int)
    return t


# ---------------------------------------------------------------- SPX / VIX panel
@functools.lru_cache(None)
def spx_vol_panel() -> pd.DataFrame:
    """S&P 500 with VIX / VIX1D / VIX9D, forward 21-day realised vol, 1-day sigmas."""
    spx = yahoo("^GSPC"); vix = cboe("VIX"); v1d = cboe("VIX1D"); v9d = cboe("VIX9D")
    df = pd.DataFrame({"spx": spx.Close, "spx_open": spx.Open,
                       "lr": np.log(spx["Close"]).diff()})
    df["vix"] = vix.Close.reindex(df.index)
    df["vix1d"] = v1d.Close.reindex(df.index)
    df["vix1d_open"] = v1d.Open.reindex(df.index)
    df["vix9d"] = v9d.Close.reindex(df.index)
    H = 21
    fwd_sq = sum(df.lr.shift(-k) ** 2 for k in range(1, H + 1))
    df["rv21_fwd"] = np.sqrt(fwd_sq * 252 / H) * 100
    df["r_cc"] = df.lr * 100
    df["r_oc"] = np.log(df.spx / df.spx_open) * 100
    df["sig_v1d_open"] = df.vix1d_open / np.sqrt(252)
    return df


def vix1d_monthly() -> pd.DataFrame:
    p = spx_vol_panel().loc["2022-05-16":].dropna(subset=["sig_v1d_open", "r_oc"])
    g = p.groupby(p.index.to_period("M"))
    mm = pd.DataFrame({"implied_vix1d_open": g.vix1d_open.apply(lambda x: np.sqrt((x ** 2).mean())),
                       "realized_oc": g.r_oc.apply(lambda x: np.sqrt((x ** 2).mean() * 252))})
    mm.index = mm.index.to_timestamp()
    return mm


def ch5_yearly() -> pd.DataFrame:
    r = spy_returns().dropna(subset=["em_daily"]).copy()
    g = r.groupby(r.index.year)
    return pd.DataFrame({
        "median_abs_intraday_pct": g.intraday.apply(lambda x: x.abs().median()),
        "median_swing_pct": g.swing.median(),
        "pct_days_daily_lt_em": g.apply(lambda x: (x.daily.abs() < x.em_daily).mean() * 100),
        "pct_days_intra_lt_em": g.apply(lambda x: (x.intraday.abs() < x.em_intra).mean() * 100),
    })


# ---------------------------------------------------------------- option maths
def bs(S, K, T, sigma, cp: str = "c", r: float = 0.0, q: float = 0.0):
    """Black-Scholes price. T in years, sigma as a decimal."""
    S, K = np.asarray(S, float), np.asarray(K, float)
    sT = sigma * np.sqrt(T)
    d1 = (np.log(S / K) + (r - q + 0.5 * sigma ** 2) * T) / sT
    d2 = d1 - sT
    if cp == "c":
        return S * np.exp(-q * T) * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    return K * np.exp(-r * T) * norm.cdf(-d2) - S * np.exp(-q * T) * norm.cdf(-d1)


def bs_greeks(S, K, T, sigma, cp: str = "c", r: float = 0.0):
    """Delta, gamma, theta (per calendar day), vega (per 1 vol point)."""
    S, K = np.asarray(S, float), np.asarray(K, float)
    sT = sigma * np.sqrt(T)
    d1 = (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / sT
    d2 = d1 - sT
    pdf = norm.pdf(d1)
    gamma = pdf / (S * sT)
    vega = S * pdf * np.sqrt(T) / 100
    if cp == "c":
        delta = norm.cdf(d1)
        theta = (-S * pdf * sigma / (2 * np.sqrt(T)) - r * K * np.exp(-r * T) * norm.cdf(d2)) / 365
    else:
        delta = norm.cdf(d1) - 1
        theta = (-S * pdf * sigma / (2 * np.sqrt(T)) + r * K * np.exp(-r * T) * norm.cdf(-d2)) / 365
    return delta, gamma, theta, vega


# ---------------------------------------------------------------- 0DTE structures + Kelly
COST_PER_LEG = 0.10   # index points per leg, slippage + fees proxy (assumption)
KELLY_CASES = {"IronFly_wings_1.5sd": (0, 1.5), "IronCondor_short_1.28sd_long_1.8sd": (1.28, 1.8)}


def structure_R(k_short: float, k_long: float) -> np.ndarray:
    """Model-priced SPX 0DTE structure opened at the open, held to the close.
    Black-Scholes, r=q=0, flat vol = VIX1D open, T=1/252, continuous strikes.
    Returns P/L per trade as a fraction of max loss. NOT real fills."""
    p = spx_vol_panel().loc["2022-05-16":].dropna(subset=["vix1d_open", "spx_open", "spx"])
    S0, ST = p.spx_open.values, p.spx.values
    sT = p.vix1d_open.values / 100 * np.sqrt(1 / 252)

    def px(K, cp):
        d1 = (np.log(S0 / K) + 0.5 * sT ** 2) / sT; d2 = d1 - sT
        return S0 * norm.cdf(d1) - K * norm.cdf(d2) if cp == "c" else K * norm.cdf(-d2) - S0 * norm.cdf(-d1)
    Kps, Kcs = S0 * np.exp(-k_short * sT), S0 * np.exp(k_short * sT)
    Kpl, Kcl = S0 * np.exp(-k_long * sT), S0 * np.exp(k_long * sT)
    credit = px(Kps, "p") + px(Kcs, "c") - px(Kpl, "p") - px(Kcl, "c") - 4 * COST_PER_LEG
    payoff = (np.maximum(Kps - ST, 0) - np.maximum(Kpl - ST, 0)
              + np.maximum(ST - Kcs, 0) - np.maximum(ST - Kcl, 0))
    width = np.maximum(Kps - Kpl, Kcl - Kcs)
    return (credit - payoff) / (width - credit)


def kelly_curve(R: np.ndarray):
    fs = np.linspace(0, 1, 2001)
    with np.errstate(invalid="ignore", divide="ignore"):
        g = np.array([np.mean(np.log1p(f * R)) for f in fs])
    i = np.nanargmax(g)
    return fs, g, fs[i]


# ---------------------------------------------------------------- DCA
def lump_vs_dca(years: int, first: int = 1993, last: int | None = None) -> pd.DataFrame:
    """$1 invested at the first close of `start` (lump sum) vs the same $1 split into
    12*years equal monthly buys at each month's first close (DCA). Both valued at the
    last close of the window. Returns in percent of the amount invested. Total return."""
    px = yahoo("SPY")["Adj Close"].dropna()
    last = last or px.index[-1].year
    firsts = px.groupby(px.index.to_period("M")).head(1)
    rows = []
    for a in range(first, last + 1, years):
        b = a + years - 1
        w = px.loc[str(a):str(b)]
        if b > last or len(w) == 0:
            break
        lump = (w.iloc[-1] / w.iloc[0] - 1) * 100
        buys = firsts.loc[str(a):str(b)]
        n = 12 * years
        shares = (1 / n / buys).sum()
        invested = len(buys) / n
        dca = (shares * w.iloc[-1] / invested - 1) * 100
        rows.append({"start": a, "end": b, "lump": lump, "dca": dca, "months": len(buys)})
    return pd.DataFrame(rows).set_index("start")


# ---------------------------------------------------------------- source lines
def span(df) -> str:
    return f"{df.index[0]:%Y-%m-%d} to {df.index[-1]:%Y-%m-%d}"


def src(*names: str, extra: str = "") -> str:
    lab = {"SPY": "SPY", "QQQ": "QQQ", "^GSPC": "S&P 500 (^GSPC)", "TSLA": "TSLA", "NVDA": "NVDA",
           "^TNX": "10-yr Treasury yield (^TNX)", "^IRX": "13-week T-bill yield (^IRX)"}
    parts = []
    y = [lab[n] for n in names if n in lab]
    c = [n for n in names if n not in lab]
    if y:
        parts.append(", ".join(y) + ": Yahoo Finance")
    if c:
        parts.append(", ".join(c) + ": Cboe Global Indices")
    s = "Data: " + "; ".join(parts) + f". Through {END}."
    return s + (" " + extra if extra else "")


# ========================================================================================
# single-option payoff (Figs 4-01..4-04)
# ========================================================================================
# Helper for the four single-option payoff figures in Chapter 4 (not a figure).
def single_option(stem, title, kind, side, K, prem, note):
    S = np.linspace(K - 22, K + 22, 441)
    intr = np.maximum(S - K, 0) if kind == "call" else np.maximum(K - S, 0)
    pl = (intr - prem) if side == "long" else (prem - intr)
    be = K + prem if kind == "call" else K - prem
    fig, ax = new(FULL, 2.9)
    ax.axhline(0, color=D1, lw=0.5)
    ax.fill_between(S, pl, 0, where=pl > 0, color=D3, lw=0, label="Profit")
    ax.fill_between(S, pl, 0, where=pl < 0, facecolor="white", edgecolor=D2, hatch="////", lw=0, label="Loss")
    ax.plot(S, pl, color=INK, lw=1.4, label=f"P/L at expiration ({side} {kind})")
    ax.axvline(K, color=D1, ls=":", lw=0.7)
    ax.text(K, ax.get_ylim()[1] * (0.55 if side == "long" else 0.9) if side == "long" else ax.get_ylim()[0] * 0.5, f" strike ${K} ", fontsize=6, va="top", ha="right" if (kind == "put") == (side == "long") else "left", color=D1)
    ax.plot([be], [0], "o", ms=4, mfc="white", mec=INK, zorder=5)
    dx = 8 if kind == "call" else -8
    dy = -12 if side == "long" else 8
    ax.annotate(f"break-even ${be:g}", (be, 0), xytext=(dx, dy), textcoords="offset points",
                ha="left" if dx > 0 else "right", va="center", fontsize=6.5)
    # notes go in the empty quadrant
    pos = {("call", "long"): (0.02, 0.95, "left", "top"), ("put", "long"): (0.98, 0.95, "right", "top"),
           ("call", "short"): (0.02, 0.05, "left", "bottom"), ("put", "short"): (0.98, 0.05, "right", "bottom")}
    x, y, ha, va = pos[(kind, side)]
    ax.text(x, y, note, transform=ax.transAxes, fontsize=6.5, ha=ha, va=va, linespacing=1.4)
    ax.set_xlabel("Underlying price at expiration ($)"); ax.set_ylabel("Profit / loss per share ($)")
    ax.set_title(title, pad=16)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=6, ncol=3, borderaxespad=0.2)
    save(fig, stem, f"Example from the text: strike ${K}, premium ${prem}. One contract = 100 shares, so multiply by 100.")


# ========================================================================================
# multi-0DTE time value (Figs 4-07, 4-08)
# ========================================================================================
# Helper for Figs 4-07 / 4-08 (not a figure).
TV_S, TV_K = 421.19, 420  # SPY spot and strike in the book's 23-Oct-2023 table
MARKS = {"call": [2.610, 3.435, 4.040, 4.660, 5.145], "put": [1.660, 2.420, 2.960, 3.410, 3.825]}


def timevalue_plot(kind, stem):
    intr = max(TV_S - TV_K, 0) if kind == "call" else max(TV_K - TV_S, 0)
    tv = np.array(MARKS[kind]) - intr
    dte = np.arange(5)
    fig, ax = new(FULL, 2.9)
    multi = tv[0] * (dte + 1)
    ax.plot(dte, multi, color=INK, marker="s", ms=3.5, label="Sell a new 0DTE every day (cumulative)")
    ax.plot(dte, tv, color=D1, ls="--", marker="o", ms=3.5, label="Sell one option with n days left")
    ax.plot(dte, tv[0] * np.sqrt(dte + 1), color=D2, ls=":", label="√time rule: 0DTE value × √(n+1)")
    for x, y in zip(dte, multi):
        ax.text(x, y + 0.2, f"${y:.2f}", fontsize=6, ha="center")
    for x, y in list(zip(dte, tv))[1:]:
        ax.text(x, y - 0.45, f"${y:.2f}", fontsize=6, ha="center", color=D1)
    ax.set_xticks(dte); ax.set_xlabel("Days to expiration (DTE) / trading days covered")
    ax.set_ylabel("Time value per share ($)"); ax.set_ylim(0, multi.max() * 1.15)
    ax.set_title(f"Selling 0DTE {kind}s daily collects more time value (SPY ${TV_K} {kind}s)")
    ax.legend(loc="upper left", fontsize=6)
    record(stem.split("_")[0], time_value=tv.tolist(), five_day_multi=float(multi[-1]),
              ratio=float(multi[-1] / tv[-1]))
    save(fig, stem, f"Quotes from the 1st-edition screenshot, 23 Oct 2023, SPY ${TV_S}. Assumes the same premium every day.")


# ========================================================================================
# histogram / box plot (Ch. 5)
# ========================================================================================
# Helpers for the Chapter 5 histogram / box-plot figures (not a figure).
def hist(x, stem, title, xlabel, clip, bw, source, fig_id, extra=None):
    x = x.dropna()
    fig, ax = new()
    lo, hi = clip
    ax.hist(x.clip(lo, hi), bins=np.arange(lo, hi + bw / 2, bw), color=D2, edgecolor="white", lw=0.25)
    med = x.median(); q1, q3 = x.quantile([.25, .75])
    for v, ls, lab in [(q1, "--", "25th pct"), (med, "-", "median"), (q3, "--", "75th pct")]:
        ax.axvline(v, color=INK, ls=ls, lw=0.6)
    ax.text(0.01, 0.97, f"n = {len(x):,}\nmedian {med:+.3f}%\nIQR {q1:+.3f}% to {q3:+.3f}%\n"
            f"up {(x > 0).mean()*100:.1f}%, down {(x < 0).mean()*100:.1f}%\n"
            f"|move| ≤ 0.5%: {(x.abs() <= 0.5).mean()*100:.1f}%", transform=ax.transAxes,
            ha="left", va="top", fontsize=5.8, linespacing=1.35)
    source = source + f" Dashed: 25th/75th percentile; solid: median. End bins hold all values beyond {lo:g}% / {hi:g}%."
    pct_fmt(ax, "x")
    ax.set_xlabel(xlabel); ax.set_ylabel("Number of periods"); ax.set_title(title)
    record(fig_id, n=len(x), median=med, q1=q1, q3=q3, mean=x.mean(), std=x.std(),
              pct_up=(x > 0).mean() * 100, n_up=int((x > 0).sum()), pct_within_0_5=(x.abs() <= 0.5).mean() * 100,
              min=x.min(), min_date=x.idxmin(), max=x.max(), max_date=x.idxmax(), **(extra or {}))
    save(fig, stem, source)


def box(x, stem, title, xlabel, source, fig_id, label_extremes=2):
    x = x.dropna()
    fig, ax = new(FULL, 2.3)
    b = ax.boxplot(x, vert=False, widths=0.5, patch_artist=True, whis=1.5,
                   flierprops=dict(marker="o", ms=2.2, mfc="none", mec=D1, mew=0.5),
                   medianprops=dict(color=INK, lw=1.2), boxprops=dict(facecolor=D3, lw=0.6),
                   whiskerprops=dict(lw=0.6), capprops=dict(lw=0.6))
    q1, med, q3 = x.quantile([.25, .5, .75])
    iqr = q3 - q1
    out = x[(x < q1 - 1.5 * iqr) | (x > q3 + 1.5 * iqr)]
    for side in (x.nsmallest(label_extremes), x.nlargest(label_extremes)):
        for i, d in enumerate(side.index):
            ax.annotate(f"{d:%b %Y}\n{x[d]:+.1f}%", (x[d], 1), xytext=(0, 12 if i % 2 == 0 else -20),
                        textcoords="offset points", fontsize=5.3, ha="center", color=D1,
                        arrowprops=dict(arrowstyle="-", lw=0.3, color=D2))
    ax.set_yticks([]); ax.set_ylim(0.45, 1.75)
    ax.text(0.01, 0.97, f"median {med:+.2f}% · IQR {q1:+.2f}% to {q3:+.2f}% · outliers {len(out):,} of {len(x):,}",
            transform=ax.transAxes, fontsize=6.3, va="top")
    pct_fmt(ax, "x"); ax.set_xlabel(xlabel); ax.set_title(title)
    record(fig_id, n=len(x), median=med, q1=q1, q3=q3, n_outliers=len(out),
              min=x.min(), min_date=x.idxmin(), max=x.max(), max_date=x.idxmax())
    save(fig, stem, source)


# ========================================================================================
# |move| vs VIX scatter (Figs 5-26, 5-27, 5-29)
# ========================================================================================
# Helper for Figs 5-26, 5-27, 5-29: |SPY move| vs VIX, split by the book's expected move.
def vix_scatter(stem, fig_id, ycol, vcol, title, ylabel, note):
    r = spy_returns().dropna(subset=[ycol, vcol])
    if r.index[0].year < 1993:
        pass
    y = r[ycol].abs() if ycol != "swing" else r[ycol]
    v = r[vcol]; em = v / np.sqrt(252)
    inside = y < em
    fig, ax = new(FULL, 3.3)
    ax.scatter(v[inside], y[inside], s=1.2, color=D2, alpha=0.6, lw=0, rasterized=True,
               label=f"Move < VIX/√252 ({inside.mean()*100:.1f}% of days)")
    ax.scatter(v[~inside], y[~inside], s=1.6, color=INK, lw=0, rasterized=True,
               label=f"Move ≥ VIX/√252 ({(~inside).mean()*100:.1f}%)")
    b, a = np.polyfit(v, y, 1)
    g = np.linspace(v.min(), v.max(), 50)
    ax.plot(g, a + b * g, color=INK, ls="--", lw=0.9, label=f"Least squares: y = {b:.4f}·VIX {a:+.3f}")
    ax.plot(g, g / np.sqrt(252), color=INK, ls=":", lw=0.9, label="Expected move: VIX/√252 = 0.0630·VIX")
    ax.set_xlabel(note); ax.set_ylabel(ylabel); pct_fmt(ax)
    ax.set_ylim(0, min(y.max() * 1.05, 15)); ax.legend(loc="upper left", fontsize=6, markerscale=4)
    ax.set_title(title)
    record(fig_id, pct_inside=inside.mean() * 100, slope=b, intercept=a, n=len(y),
              pct_inside_1993_2023=inside.loc[:"2023-01-27"].mean() * 100,
              pct_inside_2023_on=inside.loc["2023-01-30":].mean() * 100)
    save(fig, stem, src("SPY", "VIX", extra=f"{r.index[0]:%Y-%m-%d} onward. Each dot is one trading day."))


# ========================================================================================
# QQQ vs SPY scatter (Figs 5-33, 5-35, 5-36)
# ========================================================================================
# Helper for Figs 5-33, 5-35, 5-36: QQQ vs SPY yearly scatter with fitted line.
def qqq_scatter(stem, fig_id, xc, yc, title, lab, pct=True):
    t = qqq_vs_spy().iloc[:-1]       # full calendar years only
    x, y = t[xc], t[yc]
    b, a = np.polyfit(x, y, 1)
    fig, ax = new(FULL, 3.4)
    ax.scatter(x, y, s=10, color=D1, edgecolor=INK, lw=0.4, zorder=3)
    for yr in t.index:
        ax.annotate(str(yr)[2:], (x[yr], y[yr]), xytext=(3, 2), textcoords="offset points", fontsize=5, color=D1)
    g = np.linspace(x.min(), x.max(), 20)
    ax.plot(g, a + b * g, color=INK, ls="--", lw=0.8, label=f"Fit: QQQ = {b:.2f} × SPY {a:+.2f}")
    lim = [x.min(), x.max()]
    ax.plot(lim, lim, color=D2, ls=":", lw=0.8, label="QQQ = SPY")
    ax.axhline(0, color=D3, lw=0.4); ax.axvline(0, color=D3, lw=0.4)
    ax.set_xlabel(f"SPY {lab}"); ax.set_ylabel(f"QQQ {lab}")
    if pct:
        pct_fmt(ax); pct_fmt(ax, "x")
    ax.legend(loc="upper left", fontsize=6.5); ax.set_title(title)
    record(fig_id, slope=b, intercept=a, r2=np.corrcoef(x, y)[0, 1] ** 2, years=[int(t.index[0]), int(t.index[-1])])
    save(fig, stem, src("SPY", "QQQ", extra=f"Full calendar years {t.index[0]}–{t.index[-1]} (1999 from 10 Mar). Labels = year."))


# ========================================================================================
# lump sum vs DCA (Figs 6-01..6-03)
# ========================================================================================
# Helper for Figs 6-01..6-03: lump sum vs dollar-cost averaging into SPY.
def dca_plot(years, stem, fig_id):
    t = lump_vs_dca(years)
    lab = [f"{a}" if years == 1 else f"{a}–{str(int(r.end))[2:]}" for a, r in t.iterrows()]
    partial = t.months < 12 * years
    if partial.any():
        lab[-1] += "*"
    x = np.arange(len(t)); w = 0.4
    fig, ax = new(FULL, 3.0 if years > 1 else 3.2)
    ax.bar(x - w / 2, t.lump, w, color=D2, edgecolor=INK, lw=0.3, label="Lump sum on day 1")
    ax.bar(x + w / 2, t.dca, w, color="white", edgecolor=INK, hatch="////", lw=0.3, label=f"DCA: {12*years} equal monthly buys")
    ax.axhline(0, color=INK, lw=0.5)
    ax.set_xticks(x); ax.set_xticklabels(lab, rotation=90 if years == 1 else 45, ha="center" if years == 1 else "right",
                                         fontsize=6 if years == 1 else 6.5)
    pct_fmt(ax); ax.set_ylabel("Return on money invested")
    wins = int((t.dca > t.lump).sum())
    ax.set_title(f"SPY: lump sum vs {years}-year DCA — DCA won {wins} of {len(t)} periods", pad=16)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=6.5, borderaxespad=0.2)
    record(fig_id, dca_wins=wins, periods=len(t), dca_win_years=[int(i) for i in t.index[t.dca > t.lump]],
              table={int(k): [round(r.lump, 2), round(r.dca, 2)] for k, r in t.iterrows()})
    note = f" *Partial window ({int(t.months.iloc[-1])} of {12*years} months)." if partial.any() else ""
    save(fig, stem, src("SPY", extra="Total return; buys at each month's first close; valued at the window's last close." + note))


# ========================================================================================
# iron butterfly / condor risk profile (Figs 7-03, 7-04)
# ========================================================================================
# Helper for Figs 7-03 / 7-04: expiry P/L of the book's SPY iron butterfly / condor with the
# implied 1-day distribution. Replaces the thinkorswim risk-profile (images 54, 56) and order
# tickets (images 53, 55). Legs and credits are the book's; the distribution uses real data:
# SPY close and VIX1D close on 15 Nov 2023 (the day before the 16 Nov 23 expiry).
TRADE, EXPIRY = "2023-11-15", "2023-11-16"


def ironfly_plot(stem, fig_id, name, sc, sp, lc, lp, credit, legs_txt):
    spy = yahoo("SPY")["Close"]
    S0, ST = float(spy.loc[TRADE]), float(spy.loc[EXPIRY])
    iv = float(cboe("VIX1D")["Close"].loc[TRADE]) / 100
    s = iv * np.sqrt(1 / 252)
    S = np.linspace(S0 * (1 - 4.5 * s), S0 * (1 + 4.5 * s), 801)
    pl = (credit - np.maximum(S - sc, 0) + np.maximum(S - lc, 0) - np.maximum(sp - S, 0) + np.maximum(lp - S, 0)) * 100
    be_lo, be_hi = sp - credit, sc + credit
    cdf = lambda x: norm.cdf(np.log(x / S0) / s + s / 2)
    pop = cdf(be_hi) - cdf(be_lo)
    q25, q75 = S0 * np.exp(norm.ppf([0.25, 0.75]) * s - s * s / 2)
    fig, ax = new(FULL, 3.2)
    ax.axvspan(q25, q75, color="0.88", lw=0, label=f"Middle 50% of implied outcomes (${q25:.2f}–${q75:.2f})")
    ax.axhline(0, color=D1, lw=0.5)
    ax.plot(S, pl, color=INK, lw=1.5, label=f"P/L at expiry, 1 contract (credit ${credit:.2f})")
    for b, ha in ((be_lo, "right"), (be_hi, "left")):
        ax.axvline(b, color=INK, ls="--", lw=0.6)
        ax.text(b + (-0.3 if ha == "right" else 0.3), -480, f"break-even\n${b:.2f}", fontsize=6, ha=ha, va="bottom")
    ax2 = ax.twinx()
    dens = norm.pdf(np.log(S / S0) / s + s / 2) / (S * s)
    ax2.plot(S, dens, color=D1, ls=":", lw=1.0, label="Implied distribution (lognormal, VIX1D)")
    ax2.set_ylim(0, dens.max() * 1.6); ax2.set_yticks([]); ax2.spines["right"].set_visible(False)
    ax.plot([ST], [np.interp(ST, S, pl)], "v", color=INK, ms=5)
    ax.text(0.01, 0.97, legs_txt, transform=ax.transAxes, fontsize=5.8, va="top", family="DejaVu Sans Mono", linespacing=1.3)
    ax.text(0.99, 0.97, f"Max profit ${credit*100:.0f}\nMax loss ${(max(lc - sc, sp - lp) - credit)*100:.0f}\n"
            f"Model POP {pop*100:.1f}%\n▼ SPY closed ${ST:.2f}\n   on 16 Nov: {np.interp(ST, S, pl):+.0f}", transform=ax.transAxes, fontsize=6.3, ha="right", va="top", linespacing=1.4)
    ax.set_ylim(-500, max(pl.max() * 1.9, 350)); ax.set_xlim(S[0], S[-1])
    dollar_fmt(ax); ax.set_xlabel("SPY at expiration ($)"); ax.set_ylabel("Profit / loss per contract")
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=5.8, borderaxespad=0.2)
    ax.set_title(f"SPY {name}, 16 Nov 23 expiry", pad=26)
    record(fig_id, S0=S0, ST=ST, vix1d=iv * 100, credit=credit, breakevens=[be_lo, be_hi], model_pop=pop * 100,
              central50=[q25, q75], pl_at_expiry=float(np.interp(ST, S, pl)))
    save(fig, stem, src("SPY", "VIX1D", extra=f"Legs/credit from the 1st edition. Distribution: SPY ${S0:.2f} and VIX1D {iv*100:.2f} at the {TRADE} close, 1 trading day."))
    return pop


# ========================================================================================
# OWN-DATA HOOK
# ========================================================================================
# A few research notebooks and scripts need end-of-day option-chain files that this repository does
# NOT distribute (see docs/RESEARCH_ARCHIVE.md for the file list and columns). Put your own files in
# figures/data/own/ (git-ignored) or point HANDBOOK_OWN_DATA_DIR at another folder.
OWN_DATA = pathlib.Path(os.environ.get("HANDBOOK_OWN_DATA_DIR", FIG / "data" / "own"))


def own_csv(name: str, needs: str):
    """Return the path of a CSV you supplied, or print a SKIPPED notice and return None.
    Figures that depend on data you must bring never fabricate numbers."""
    f = OWN_DATA / name
    if f.exists():
        return f
    print(f"SKIPPED: requires your own data file {name} in {OWN_DATA}\n  -> {needs}")
    return None
