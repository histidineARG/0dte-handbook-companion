"""Fig 6-08 MODEL (replaces the end-of-day-quote version of 1st-ed. image51): the book's daily SPY covered-call
algorithm with MODELED option premiums, plus Cboe's published BuyWrite indices for context.

Top panel, rules as Ch. 6 'A Simple Covered Call Algorithm':
  at each close hold one SPY share and sell one call expiring the next session at the first $1 strike above
  the close; at the next close the call settles at intrinsic, max(close - strike, 0):
  OTM -> sell a new call as above; ITM by less than $3 -> sell the same strike again (roll out);
  ITM by $3 or more -> sell the first strike above the close (roll up and out).
  Premium = Black-Scholes value (r = q = 0, T = 1/252) at the VIX1D close of the sale day (Cboe one-day
  volatility index), flat across strikes (no skew). Sensitivity recorded in figure_stats.json: the same with
  the 30-day VIX close, which gives much larger premiums.
  Two fills: the model value ("mid") and the model value less an illustrative $0.02 per share.
  One share, price only (no dividends, as in the book's table), no commissions; SPY closes from Yahoo Finance.
Bottom panel: Cboe S&P 500 BuyWrite indices BXM (monthly ATM calls) and BXMW (weekly calls), and SPY total
return (Yahoo Adj Close), rebased to 100 at the first date. These are published index levels, not a model.
"""
import matplotlib.dates as mdates
import numpy as np

from common import *
from model_options import bs_price

START, ED1_END = "2022-11-10", "2023-11-10"
HAIRCUT = 0.02          # $ per share, illustrative
px = yahoo("SPY")["Close"].loc[START:]
VOLS = {"VIX1D": cboe("VIX1D")["Close"].reindex(px.index).ffill() / 100,
        "VIX": cboe("VIX")["Close"].reindex(px.index).ffill() / 100}
vix = VOLS["VIX1D"]


def sim(end, haircut, vol=None):
    vol = vix if vol is None else vol
    s = px.loc[:end]
    cash, short, roll, K = 0.0, None, False, None
    eq, log = [], dict(sold=0, otm=0, roll_out=0, roll_up=0, premium=[])
    for i, (t, S) in enumerate(s.items()):
        if short is not None:
            intr = max(S - short, 0.0)
            cash -= intr
            roll = 0 < intr < 3
            log["roll_out" if roll else ("roll_up" if intr > 0 else "otm")] += 1
            K, short = short, None
        p = 0.0
        if i < len(s) - 1:
            k = K if roll else float(np.floor(S) + 1)
            p = max(float(bs_price(S, k, vol[t] * np.sqrt(1 / 252), "c")) - haircut, 0.0)
            cash += p; log["premium"].append(p); log["sold"] += 1
            short = k
        eq.append(S + cash - p)
    return pd.Series(eq, s.index), log


def stats(x):
    r = x.pct_change().dropna(); rs = px.loc[x.index].pct_change().dropna()
    return dict(ret=(x.iloc[-1] / x.iloc[0] - 1) * 100, mdd=max_drawdown(x), vol=r.std() * np.sqrt(252) * 100,
                sharpe=r.mean() / r.std() * np.sqrt(252), beta=r.cov(rs) / rs.var())


out = {}
for name, end in (("ed1_window", ED1_END), ("extended", px.index[-1])):
    out[name] = {"spy": stats(px.loc[:end])}
    for lab, hc in (("model_mid", 0.0), ("model_less_2c", HAIRCUT)):
        eq, log = sim(end, hc)
        st = stats(eq); st.update(calls_sold=log["sold"], otm=log["otm"], roll_out=log["roll_out"],
                                 roll_up=log["roll_up"], median_premium=float(np.median(log["premium"])))
        out[name][lab] = st
        if name == "extended":
            out.setdefault("_curves", {})[lab] = eq
curves = out.pop("_curves")
out["sensitivity_vix30"] = {name: stats(sim(end, 0.0, VOLS["VIX"])[0]) for name, end in
                            (("ed1_window", ED1_END), ("extended", px.index[-1]))}

bx = pd.DataFrame({"BXM": cboe("BXM").iloc[:, 0], "BXMW": cboe("BXMW").iloc[:, 0]}).loc[START:]
tr = yahoo("SPY")["Adj Close"].loc[START:]
idx = pd.concat([bx, tr.rename("SPY total return")], axis=1).dropna()
idx = idx / idx.iloc[0] * 100

fig, (ax, ax2) = new(FULL, 4.4, nrows=2, sharex=True, gridspec_kw={"height_ratios": [1.5, 1]})
ex, e1 = out["extended"], out["ed1_window"]
ax.plot(px.index, px, color=D1, ls="--", lw=0.8, label=f"SPY (price only): {ex['spy']['ret']:+.1f}%, max DD {ex['spy']['mdd']:.1f}%")
ax.plot(curves["model_mid"].index, curves["model_mid"], color=D2, lw=0.7,
        label=f"Covered call, modeled premium: {ex['model_mid']['ret']:+.1f}%, max DD {ex['model_mid']['mdd']:.1f}%")
ax.plot(curves["model_less_2c"].index, curves["model_less_2c"], color=INK, lw=0.9,
        label=f"Covered call, modeled − $0.02: {ex['model_less_2c']['ret']:+.1f}%, max DD {ex['model_less_2c']['mdd']:.1f}%")
ax.axvline(pd.Timestamp(ED1_END), color=D1, lw=0.5, ls=":")
ax.text(pd.Timestamp(ED1_END), ax.get_ylim()[1] * 0.99,
        f" 1st-ed. window to {ED1_END}:\n SPY {e1['spy']['ret']:+.1f}%, modeled {e1['model_mid']['ret']:+.1f}%,"
        f"\n modeled − $0.02 {e1['model_less_2c']['ret']:+.1f}%", fontsize=5.5, va="top")
dollar_fmt(ax); ax.set_ylabel("One share + option cash ($)")
ax.legend(loc="lower right", fontsize=5.5); ax.grid(axis="y", color=D3, lw=0.4)
ax.set_title(f"Daily 0DTE covered call vs SPY (modeled premiums), {px.index[0]:%b %Y}–{px.index[-1]:%b %Y}", fontsize=8.5)
for c, ls, col in (("SPY total return", "--", D1), ("BXM", "-", INK), ("BXMW", ":", INK)):
    ax2.plot(idx.index, idx[c], ls=ls, color=col, lw=0.8,
             label=f"{c if c != 'SPY total return' else 'SPY total return'}: {idx[c].iloc[-1] - 100:+.1f}%")
ax2.set_ylabel("Index, start = 100"); ax2.legend(fontsize=5.5, loc="upper left")
ax2.set_title("Published Cboe BuyWrite indices (monthly BXM, weekly BXMW)", fontsize=7.5)
ax2.xaxis.set_major_locator(mdates.YearLocator()); ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
out["buywrite_indices_pct"] = {c: float(idx[c].iloc[-1] - 100) for c in idx}
out["assumptions"] = {"vol": "VIX1D close of sale day", "haircut_per_share": HAIRCUT, "T": "1/252", "strike_grid": 1.0}
record("fig6-08m", **out)
save(fig, "fig6-08_daily_covered_call_model",
     "SPY closes from Yahoo Finance; VIX1D, BXM, BXMW from Cboe. Option premiums modeled with Black-Scholes at the "
     "VIX1D close (flat vol, no skew), not quotes; illustrative $0.02 haircut. One share, price only, no fees.")
