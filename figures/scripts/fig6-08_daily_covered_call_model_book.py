"""Fig 6-8 as printed in the 2026 edition: the daily 1DTE covered-call model (top) and the published Cboe BuyWrite
indices (bottom). Same model, rules and numbers as fig6-08_daily_covered_call_model.py; only the labels and layout
differ (the model is called the "1DTE" covered call, because each call is sold at one close and settles at the next).

Rules (Chapter 6): at each close hold one SPY share and sell one call expiring at the next close at the first whole-dollar
strike above the close; settle at intrinsic value max(close - strike, 0); an in-the-money amount below $3 keeps the strike.
Premium = Black-Scholes (r = q = 0, T = 1/252) at the VIX1D close of the sale day, flat across strikes, with and without an
illustrative $0.02 per share reduction. One share, price only, no fees. Bottom panel: Cboe BXM and BXMW and SPY total return,
rebased to 100. Data: Yahoo Finance (SPY) and Cboe Global Indices (VIX1D, BXM, BXMW), downloaded and cached by common.py.

Output: figures/out/fig6-08_daily_covered_call_model_book.png  (run: python figures/scripts/fig6-08_daily_covered_call_model_book.py)
If figures/out/figure_stats.json holds the numbers recorded by fig6-08_daily_covered_call_model.py, they are compared and
the result is printed.
"""
import json

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from common import OUT, cboe, max_drawdown, yahoo
from model_options import bs_price

START, ED1_END, END_DAY = "2022-11-10", "2023-11-10", "2026-10-30"
px = yahoo("SPY")["Close"].loc[START:END_DAY]
vix = cboe("VIX1D")["Close"].reindex(px.index).ffill() / 100


def sim(end, haircut):
    s = px.loc[:end]
    cash, short, roll, K = 0.0, None, False, None
    eq = []
    for i, (t, S) in enumerate(s.items()):
        if short is not None:
            intr = max(S - short, 0.0)
            cash -= intr
            roll = 0 < intr < 3
            K, short = short, None
        p = 0.0
        if i < len(s) - 1:
            k = K if roll else float(np.floor(S) + 1)
            p = max(float(bs_price(S, k, vix[t] * np.sqrt(1 / 252), "c")) - haircut, 0.0)
            cash += p
            short = k
        eq.append(S + cash - p)
    return pd.Series(eq, s.index)


def stats(x):
    r = x.pct_change().dropna()
    rs = px.loc[x.index].pct_change().dropna()
    return dict(ret=(x.iloc[-1] / x.iloc[0] - 1) * 100, mdd=max_drawdown(x), vol=r.std() * np.sqrt(252) * 100,
                sharpe=r.mean() / r.std() * np.sqrt(252), beta=r.cov(rs) / rs.var())


stat_file = OUT / "figure_stats.json"
old = json.loads(stat_file.read_text()).get("fig6-08m") if stat_file.exists() else None
curves, mismatches = {}, 0
for window, end in (("ed1_window", ED1_END), ("extended", END_DAY)):
    for label, haircut in (("model_mid", 0.0), ("model_less_2c", 0.02)):
        eq = sim(end, haircut)
        if window == "extended":
            curves[label] = eq
        if old:
            new = stats(eq)
            for k in ("ret", "mdd", "vol", "sharpe", "beta"):
                mismatches += not np.isclose(new[k], old[window][label][k], rtol=1e-8, atol=1e-8)
print("compared with fig6-08_daily_covered_call_model.py:",
      "figure_stats.json not found, skipped" if not old else f"{mismatches} mismatches")

bx = {s: cboe(s).iloc[:, 0] for s in ("BXM", "BXMW")}
tr = yahoo("SPY")["Adj Close"]
idx = pd.DataFrame({**bx, "SPY total return": tr}).loc[START:END_DAY].dropna()
idx = idx / idx.iloc[0] * 100
spy_ret = (px.iloc[-1] / px.iloc[0] - 1) * 100

plt.rcdefaults()   # common.py sets the print style of the other figures; this one uses matplotlib defaults
plt.rcParams.update({"font.size": 7, "axes.spines.top": False, "axes.spines.right": False, "savefig.facecolor": "white"})
fig, (ax, ax2) = plt.subplots(2, 1, figsize=(6.2, 5.4), sharex=True, gridspec_kw={"height_ratios": [1.55, 1]},
                              layout="constrained")
ax.plot(px, color=".5", ls="--", label=f"SPY price only: {spy_ret:+.1f}%")
for lab, ls, color, title in [("model_mid", "-", ".1", "Modeled 1DTE covered call"),
                              ("model_less_2c", ":", ".35", "Model less $0.02 per premium")]:
    z = curves[lab]
    ax.plot(z, ls=ls, color=color, label=f"{title}: {(z.iloc[-1] / z.iloc[0] - 1) * 100:+.1f}%")
ax.axvline(pd.Timestamp(ED1_END), color=".6", ls=":", lw=.7)
ax.set_title("Daily 1DTE covered call vs SPY — modeled premiums", loc="left")
ax.set_ylabel("One share + option cash (USD)")
ax.legend(loc="upper left", frameon=False, fontsize=6)
for key, ls, col in [("SPY total return", "--", ".5"), ("BXM", "-", ".1"), ("BXMW", ":", ".2")]:
    ax2.plot(idx[key], ls=ls, color=col, label=f"{key}: {idx[key].iloc[-1] - 100:+.1f}%")
ax2.set_title("Published Cboe BuyWrite indices and SPY total return", loc="left", fontsize=8)
ax2.set_ylabel("Index level (start = 100)")
ax2.set_xlabel("Date")
ax2.legend(frameon=False, fontsize=6)
fig.text(.02, -.015, "Nov 10, 2022–Oct 30, 2026. Sources: Yahoo SPY; Cboe VIX1D, BXM, BXMW.\n"
         "Option premiums: Black–Scholes, flat VIX1D volatility, r=q=0, 1/252 year. Price-only top panel; no fees/taxes.",
         fontsize=6)
fig.savefig(OUT / "fig6-08_daily_covered_call_model_book.png", dpi=220, bbox_inches="tight")
plt.close(fig)
print("saved", OUT / "fig6-08_daily_covered_call_model_book.png")
