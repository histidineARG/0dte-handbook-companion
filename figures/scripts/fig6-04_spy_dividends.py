"""Fig 6-04 (1st ed. image45): SPY dividends per share by year and dividend yield
(annual dividends / year-end price). Full calendar years only."""
import pandas as pd
import numpy as np
from common import *
s = yahoo("SPY")
last_full = pd.Timestamp(END).year - 1
div = s["Dividends"].groupby(s.index.year).sum().loc[:last_full]
px = s["Close"].groupby(s.index.year).last().loc[:last_full]
yld = div / px * 100
fig, ax = new()
ax.plot(div.index, div, color=INK, marker="o", ms=2.3, label="Dividends per share (left)")
ax2 = ax.twinx(); ax2.spines["right"].set_visible(True)
ax2.plot(yld.index, yld, color=D1, ls="--", marker="s", ms=2, label="Dividend yield (right)")
ax.set_ylabel("Dividends per share ($)"); ax2.set_ylabel("Yield = dividends / year-end price"); pct_fmt(ax2, decimals=1)
ax.set_ylim(0, None); ax2.set_ylim(0, None)
n = div.index[-1] - div.index[0]
cagr = ((div.iloc[-1] / div.iloc[0]) ** (1 / n) - 1) * 100
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=6.5)
ax.set_title(f"SPY dividends, {div.index[0]}–{div.index[-1]}: ${div.iloc[0]:.2f} → ${div.iloc[-1]:.2f} ({cagr:.1f}% a year)")
dd = div.loc[1994:]; dn = dd.index[-1] - dd.index[0]
record("fig6-04", div_first=div.iloc[0], div_last=div.iloc[-1], cagr=cagr,
          cagr_from_1994=((dd.iloc[-1] / dd.iloc[0]) ** (1 / dn) - 1) * 100, mean_yield=yld.mean(),
          max_yield=yld.max(), max_yield_year=int(yld.idxmax()), min_yield=yld.min(), min_yield_year=int(yld.idxmin()),
          last_yield=yld.iloc[-1], mean_div=div.mean(), div={int(k): round(v, 3) for k, v in div.items()})
save(fig, "fig6-04_spy_dividends", src("SPY", extra="Cash dividends by ex-date year. 1993 is a partial year (SPY launched 29 Jan)."))
