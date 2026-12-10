"""Fig 6-05 (1st ed. image46): SPY with dividends reinvested (DRIP) vs dividends taken as cash."""
from common import *
s = yahoo("SPY")
drip = (s["Adj Close"] / s["Adj Close"].iloc[0] - 1) * 100
cash = ((s["Close"] + s["Dividends"].cumsum()) / s["Close"].iloc[0] - 1) * 100
price = (s["Close"] / s["Close"].iloc[0] - 1) * 100
fig, ax = new()
ax.plot(drip.index, drip, color=INK, lw=0.8, label=f"Dividends reinvested (DRIP): {drip.iloc[-1]:,.0f}%")
ax.plot(cash.index, cash, color=D1, ls="--", lw=0.8, label=f"Dividends kept as cash: {cash.iloc[-1]:,.0f}%")
ax.plot(price.index, price, color=D2, ls=":", lw=0.8, label=f"Price only: {price.iloc[-1]:,.0f}%")
pct_fmt(ax); ax.set_ylabel("Cumulative return"); ax.legend(loc="upper left", fontsize=6.5)
ax.grid(axis="y", color=D3, lw=0.4)
ax.set_title(f"SPY: the value of reinvesting dividends, 1993–{s.index[-1].year}")
record("fig6-05", drip=drip.iloc[-1], cash=cash.iloc[-1], price=price.iloc[-1])
save(fig, "fig6-05_drip_vs_no_drip", src("SPY", extra="One share bought 29 Jan 1993. No taxes or fees."))
