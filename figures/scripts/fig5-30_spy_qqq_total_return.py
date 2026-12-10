"""Fig 5-30 (1st ed. image35): SPY vs QQQ cumulative total return since QQQ's launch."""
from common import *
q = yahoo("QQQ")["Adj Close"].dropna(); s = yahoo("SPY")["Adj Close"].reindex(q.index)
fig, ax = new()
for x, lab, ls, c in [(s, "SPY", "-", INK), (q, "QQQ", "--", D1)]:
    cum = (x / x.iloc[0] - 1) * 100
    ax.plot(cum.index, cum, ls=ls, color=c, lw=0.8, label=f"{lab}: {cum.iloc[-1]:,.0f}%")
pct_fmt(ax); ax.set_ylabel("Cumulative total return"); ax.legend(loc="upper left")
ax.grid(axis="y", color=D3, lw=0.4)
ax.set_title(f"SPY and QQQ total return, {q.index[0]:%b %Y}–{q.index[-1]:%b %Y}")
record("fig5-30", spy=(s.iloc[-1] / s.iloc[0] - 1) * 100, qqq=(q.iloc[-1] / q.iloc[0] - 1) * 100,
          qqq_max_dd=max_drawdown(q), spy_max_dd=max_drawdown(s))
save(fig, "fig5-30_spy_qqq_total_return", src("SPY", "QQQ", extra="Adjusted close, from QQQ's first day (10 Mar 1999)."))
