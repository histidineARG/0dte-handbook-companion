"""Model-priced one-day S&P 500 option structures from public data only.

Used by the model-based replacements of Figures 11-1..11-3, 12-2, 12-3, 12-5, 12-6, 13-4, 13-5
(repository stems fig21-0x / fig22-0x / fig23-0x ``*_model``) and Figure 6-8.

Inputs (all public):
* S&P 500 daily open/high/low/close: Yahoo Finance ^GSPC (``common.yahoo``).
* VIX and VIX1D daily open/close: Cboe Global Indices history files (``common.cboe``).
* Event lists: figures/data/public/presidential_events.csv and tariff_events.csv.

Model (every option value here is MODELED, never a quote):
* Black-Scholes, r = q = 0, one flat volatility per trade (no skew), continuous strikes.
* "Next-day" trades (Chapters 11 and 12): enter at the close of T-1, settle at the close of T,
  volatility = VIX close of T-1, T = 1/252. This mirrors the end-of-day proxy the chapters use,
  including the overnight gap.
* "Same-day" trades (Chapter 13): enter at the open, settle at the close of the same session,
  volatility = VIX1D at the open, T = 1/252 (the convention of Chapter 5).
* Costs: an illustrative COST_AT_REF index points per leg at SPX = 5,000, scaled with the index
  level (0 = the "mid" sensitivity). Vertical width WIDTH_AT_REF points at SPX = 5,000, scaled.
* P/L is reported in index points rescaled to SPX = 5,000 (``*_pts``) so 1990 and 2026 trades
  are comparable, or per unit of maximum loss (strangle: per unit of the ATM straddle).
All parameters are illustrative examples, not anyone's trading settings.
"""
from __future__ import annotations

import functools

import numpy as np
import pandas as pd
from scipy.stats import norm

from common import cboe, yahoo

REF = 5000.0             # SPX level used to express points
COST_AT_REF = 0.10       # index points per leg at SPX 5,000 (illustrative)
WIDTH_AT_REF = 10.0      # vertical width in points at SPX 5,000 (illustrative)
T_DAY = 1 / 252
DELTA_VERT, DELTA_STRANGLE, FLY_WINGS = 0.10, 0.16, 1.5

STRUCTS = ["put_vertical", "call_vertical", "iron_condor", "iron_fly", "strangle"]
LABEL = {"put_vertical": "Put vert.\n0.10Δ", "call_vertical": "Call vert.\n0.10Δ",
         "iron_condor": "Iron\ncondor", "iron_fly": "Iron fly\n±1.5 IM", "strangle": "Strangle\n0.16Δ"}
MODEL_NOTE = ("Option values modeled with Black-Scholes (flat vol, no skew), not quotes; "
              "illustrative parameters.")


# ---------------------------------------------------------------- pricing
def bs_price(S, K, sT, cp):
    """Black-Scholes with r = q = 0; sT = sigma * sqrt(T) (decimal)."""
    S, K, sT = np.asarray(S, float), np.asarray(K, float), np.asarray(sT, float)
    d1 = (np.log(S / K) + 0.5 * sT ** 2) / sT
    d2 = d1 - sT
    if cp == "c":
        return S * norm.cdf(d1) - K * norm.cdf(d2)
    return K * norm.cdf(-d2) - S * norm.cdf(-d1)


def bs_delta(S, K, sT, cp):
    d1 = (np.log(np.asarray(S, float) / np.asarray(K, float)) + 0.5 * np.asarray(sT) ** 2) / np.asarray(sT)
    return norm.cdf(d1) if cp == "c" else norm.cdf(d1) - 1


def strike_for_delta(S, sT, delta, cp):
    """Strike whose Black-Scholes |delta| equals `delta` (r = q = 0)."""
    S, sT = np.asarray(S, float), np.asarray(sT, float)
    d1 = norm.ppf(delta) if cp == "c" else -norm.ppf(delta)
    return S * np.exp(-d1 * sT + 0.5 * sT ** 2)


def structures(S0, ST, vol, T=T_DAY, cost_at_ref=COST_AT_REF, width_at_ref=WIDTH_AT_REF) -> pd.DataFrame:
    """P/L of the five structures for vectors of entry price S0, settlement ST and annual vol (decimal).

    Columns: <name>_pts (points at SPX 5,000), <name>_r (per unit of max loss; strangle per straddle),
    straddle (actual points), sigma_move (actual points), credit and max loss per structure."""
    S0, ST, vol = (np.asarray(x, float) for x in (S0, ST, vol))
    sT = vol * np.sqrt(T)
    c, w = cost_at_ref * S0 / REF, width_at_ref * S0 / REF
    P = lambda K: bs_price(S0, K, sT, "p")
    C = lambda K: bs_price(S0, K, sT, "c")
    put = lambda K: np.maximum(K - ST, 0)
    call = lambda K: np.maximum(ST - K, 0)

    kp, kc = strike_for_delta(S0, sT, DELTA_VERT, "p"), strike_for_delta(S0, sT, DELTA_VERT, "c")
    straddle = C(S0) + P(S0)
    out = {"straddle": straddle, "sigma_move": S0 * sT, "move": np.abs(ST - S0)}

    cr_p = P(kp) - P(kp - w) - 2 * c
    pl_p = cr_p - (put(kp) - put(kp - w))
    cr_c = C(kc) - C(kc + w) - 2 * c
    pl_c = cr_c - (call(kc) - call(kc + w))
    cr_ic = cr_p + cr_c
    pl_ic = pl_p + pl_c
    lo, hi = S0 - FLY_WINGS * straddle, S0 + FLY_WINGS * straddle
    cr_f = straddle - P(lo) - C(hi) - 4 * c
    pl_f = cr_f - (put(S0) - put(lo) + call(S0) - call(hi))
    kp16, kc16 = strike_for_delta(S0, sT, DELTA_STRANGLE, "p"), strike_for_delta(S0, sT, DELTA_STRANGLE, "c")
    cr_s = P(kp16) + C(kc16) - 2 * c
    pl_s = cr_s - (put(kp16) + call(kc16))

    risk = {"put_vertical": w - cr_p, "call_vertical": w - cr_c, "iron_condor": w - cr_ic,
            "iron_fly": FLY_WINGS * straddle - cr_f, "strangle": straddle}
    pl = {"put_vertical": pl_p, "call_vertical": pl_c, "iron_condor": pl_ic, "iron_fly": pl_f, "strangle": pl_s}
    cr = {"put_vertical": cr_p, "call_vertical": cr_c, "iron_condor": cr_ic, "iron_fly": cr_f, "strangle": cr_s}
    for k in STRUCTS:
        out[f"{k}_pts"] = pl[k] * REF / S0
        out[f"{k}_r"] = pl[k] / risk[k]
        out[f"{k}_actual_pts"] = pl[k]
        out[f"{k}_credit"] = cr[k]
        out[f"{k}_maxloss"] = risk[k]
    return pd.DataFrame(out)


# ---------------------------------------------------------------- public data panel
@functools.lru_cache(None)
def panel() -> pd.DataFrame:
    """S&P 500 daily bars with prior-close VIX, VIX1D open/close and the 200-day trend label (known at T-1)."""
    spx = yahoo("^GSPC")
    vix, v1d = cboe("VIX"), cboe("VIX1D")
    d = pd.DataFrame({"open": spx.Open, "high": spx.High, "low": spx.Low, "close": spx.Close})
    d["prev_close"] = d.close.shift(1)
    vc = vix.Close.reindex(d.index)
    vc = vc.where(vc >= 5)                     # drop bad prints (e.g. 0.58 on 2024-10-17)
    d["vix"], d["vix_prev"] = vc, vc.shift(1)
    sma = d.close.rolling(200).mean()
    above = d.close.shift(1) > sma.shift(1)
    d["trend"] = np.where(sma.shift(1).isna(), None, np.where(above, "bull", "bear"))
    d["v1d_open"] = v1d.Open.reindex(d.index)
    d["v1d_close"] = v1d.Close.reindex(d.index)
    d["v1d_prev"] = d.v1d_close.shift(1)
    return d.iloc[1:]


def vix_terciles(v: pd.Series) -> tuple[float, float]:
    return float(v.quantile(1 / 3)), float(v.quantile(2 / 3))


@functools.lru_cache(None)
def next_day(cost_at_ref: float = COST_AT_REF, vol_mult: float = 1.0) -> pd.DataFrame:
    """Every session: enter at the T-1 close, settle at the T close, priced at the T-1 VIX close
    (times `vol_mult`, a sensitivity; 1.0 = VIX as published)."""
    p = panel().dropna(subset=["prev_close", "vix_prev", "close"])
    s = structures(p.prev_close.values, p.close.values, p.vix_prev.values / 100 * vol_mult, cost_at_ref=cost_at_ref)
    s.index = p.index
    s["trend"], s["vix_prev"] = p.trend, p.vix_prev
    s["cc_pct"] = (p.close / p.prev_close - 1) * 100
    return s


def regime_sample(cost_at_ref: float = COST_AT_REF, vol_mult: float = 1.0) -> pd.DataFrame:
    s = next_day(cost_at_ref, vol_mult).dropna(subset=["trend"]).copy()
    lo, hi = vix_terciles(s.vix_prev)
    s["vix_tercile"] = np.where(s.vix_prev <= lo, "low", np.where(s.vix_prev <= hi, "mid", "high"))
    s.attrs["vix_edges"] = (lo, hi)
    return s


def outcome(x: pd.DataFrame, k: str) -> dict:
    v = x[f"{k}_pts"]
    return {"n": int(len(v)), "win": float((v > 0).mean() * 100) if len(v) else np.nan,
            "mean_pts": float(v.mean()) if len(v) else np.nan, "mean_r": float(x[f"{k}_r"].mean()) if len(v) else np.nan,
            "p5": float(v.quantile(0.05)) if len(v) else np.nan, "worst": float(v.min()) if len(v) else np.nan,
            "worst_date": str(v.idxmin().date()) if len(v) else ""}


def hit_rates(x: pd.DataFrame) -> dict:
    return {"n": int(len(x)), "inside_straddle": float((x.move < x.straddle).mean() * 100),
            "inside_1sd": float((x.move < x.sigma_move).mean() * 100)}


# ---------------------------------------------------------------- same-day (open -> close) delta strikes
DELTAS = [0.05, 0.10, 0.16, 0.20, 0.30]
PERIODS_13 = {"2022": ("2022-01-01", "2022-12-31"), "2024–2026": ("2024-01-01", "2026-12-31")}


@functools.lru_cache(None)
def same_day_strikes() -> pd.DataFrame:
    """Open-to-close trades priced at the VIX1D open: strike distance and finish-in-the-money flag per delta."""
    p = panel().dropna(subset=["open", "close", "v1d_open"])
    sT = p.v1d_open.values / 100 * np.sqrt(T_DAY)
    S0, ST = p.open.values, p.close.values
    straddle = bs_price(S0, S0, sT, "c") + bs_price(S0, S0, sT, "p")
    rows = []
    for d in DELTAS:
        for cp in ("p", "c"):
            K = strike_for_delta(S0, sT, d, cp)
            itm = ST < K if cp == "p" else ST > K
            rows.append(pd.DataFrame({"date": p.index, "delta": d, "right": cp, "dist_pct": (K / S0 - 1) * 100,
                                      "dist_straddles": (K - S0) / straddle, "itm": itm}))
    out = pd.concat(rows, ignore_index=True)
    out["period"] = None
    for name, (a, b) in PERIODS_13.items():
        out.loc[(out.date >= a) & (out.date <= b), "period"] = name
    return out


def itm_table(t: pd.DataFrame) -> pd.DataFrame:
    g = t.dropna(subset=["period"]).groupby(["period", "right", "delta"])
    return pd.DataFrame({"itm_pct": g.itm.mean() * 100, "n": g.itm.size(),
                         "dist_pct": g.dist_pct.median(), "dist_straddles": g.dist_straddles.median()}).reset_index()


def delta_for_itm(tab: pd.DataFrame, target: float = 10.0) -> pd.DataFrame:
    """Interpolate the delta (and distance) whose realised ITM rate equals `target` percent."""
    rows = []
    for (per, r), g in tab.groupby(["period", "right"]):
        g = g.sort_values("delta")
        x, y = g.itm_pct.values, g.delta.values
        if not (x.min() <= target <= x.max()):
            rows.append({"period": per, "right": r, "delta": np.nan}); continue
        d = float(np.interp(target, x, y))
        rows.append({"period": per, "right": r, "delta": d,
                     "dist_pct": float(np.interp(target, x, g.dist_pct.values)),
                     "dist_straddles": float(np.interp(target, x, g.dist_straddles.values))})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- shared plot: win rate + mean P/L by group
def win_and_mean_plot(groups, title, stem, source, record_id, extra_record=None, height=4.0):
    """groups: list of (label, DataFrame). Upper panel win rate, lower panel mean P/L per unit of max loss
    (strangle: per unit of straddle), five structures on the x axis, one bar per group."""
    from common import D1, D2, D3, FULL, INK, new, record, save
    styles = [(D3, ""), (D2, ""), (D1, ""), ("white", "////"), (INK, ""), ("white", "....")]
    fig, (ax, ax2) = new(FULL, height, nrows=2, sharex=True, gridspec_kw={"height_ratios": [1.2, 1]})
    x = np.arange(len(STRUCTS)); n = len(groups); bw = 0.8 / n
    rec = {}
    for j, (lab, g) in enumerate(groups):
        o = {k: outcome(g, k) for k in STRUCTS}
        col, h = styles[j % len(styles)]
        xs = x - 0.4 + bw * (j + 0.5)
        ax.bar(xs, [o[k]["win"] for k in STRUCTS], bw, color=col, hatch=h, edgecolor=INK, lw=0.3,
               label=f"{lab} (n={len(g):,})")
        ax2.bar(xs, [o[k]["mean_r"] * 100 for k in STRUCTS], bw, color=col, hatch=h, edgecolor=INK, lw=0.3)
        rec[lab] = {k: {kk: o[k][kk] for kk in ("n", "win", "mean_pts", "mean_r", "p5", "worst", "worst_date")}
                    for k in STRUCTS}
    ax.set_ylim(0, 100); ax.set_ylabel("Win rate (%)")
    ax.legend(fontsize=5.4, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0), handlelength=1.6,
              columnspacing=0.8)
    ax2.axhline(0, color=INK, lw=0.5)
    ax2.set_ylabel("Mean P/L, % of max loss\n(strangle: % of straddle)")
    ax2.set_xticks(x, [LABEL[k] for k in STRUCTS], fontsize=6.5)
    fig.suptitle(title, fontsize=8.5)
    record(record_id, cost_per_leg_at_spx5000=COST_AT_REF, width_at_spx5000=WIDTH_AT_REF,
           groups=rec, **(extra_record or {}))
    fig.tight_layout(rect=(0, 0.075, 1, 1))
    save(fig, stem, source, tight=False)
