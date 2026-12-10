"""Fig 5-09 (1st ed. image14): SPY cumulative total return since inception (1993-01-29).
1st ed.: 1993-2023; extended to the latest date."""
import numpy as np
import pandas as pd
from common import *
px = yahoo("SPY")["Adj Close"].dropna()
cum = (px / px.iloc[0] - 1) * 100
yrs = (px.index[-1] - px.index[0]).days / 365.25
cagr = ((px.iloc[-1] / px.iloc[0]) ** (1 / yrs) - 1) * 100
fig, ax = new()
ax.plot(cum.index, cum, color=INK, lw=0.7)
ed1 = cum.loc[:"2023-01-27"].iloc[-1]
ax.axvline(pd.Timestamp("2023-01-27"), color=D2, ls=":", lw=0.7)
ax.text(pd.Timestamp("2023-01-27"), ed1 * 1.9, "1st edition\ndata ended\n27 Jan 2023 ", fontsize=6, ha="right", color=D1)
ax.text(0.02, 0.95, f"Total return {cum.iloc[-1]:,.0f}% ({cagr:.2f}% a year compounded)\nDividends reinvested",
        transform=ax.transAxes, fontsize=6.5, va="top")
pct_fmt(ax); ax.set_ylabel("Cumulative total return")
ax.set_title(f"SPY total return since inception, 1993–{px.index[-1].year}")
ax.grid(axis="y", color=D3, lw=0.4)
record("fig5-09", total_return_pct=cum.iloc[-1], cagr_pct=cagr, total_return_to_2023_01_27=ed1)
save(fig, "fig5-09_spy_total_return", src("SPY", extra="Adjusted close (dividends reinvested)."))
