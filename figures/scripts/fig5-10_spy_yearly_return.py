"""Fig 5-10 (1st ed. image15): SPY calendar-year total return. 1993-2022 -> 1993-latest."""
from common import *
t = yearly_table("SPY")
last = t.index[-1]
fig, ax = new()
cols = [INK if r < 0 else D2 for r in t.ret]
bars = ax.bar(t.index, t.ret, color=cols, width=0.75, edgecolor=INK, lw=0.3)
bars[-1].set_hatch("////"); bars[-1].set_facecolor("white")
ax.axhline(0, color=INK, lw=0.5)
for y in t.index[t.ret < 0]:
    ax.text(y, t.ret[y] - 1.5, f"{t.ret[y]:.0f}", fontsize=5.5, ha="center", va="top")
pct_fmt(ax); ax.set_ylabel("Total return")
ax.set_xticks(range(1993, last + 1, 3))
neg = int((t.loc[:last - 1].ret < 0).sum()); full = len(t) - 1
ax.set_title(f"SPY yearly total return, 1993–{last}")
ax.text(0.99, 0.97, f"{neg} losing years out of {full} full years", transform=ax.transAxes, ha="right", va="top", fontsize=6.5)
record("fig5-10", n_negative_full_years=neg, n_full_years=full, mean_return=t.loc[:last - 1].ret.mean(),
          returns={int(k): round(v, 2) for k, v in t.ret.items()})
save(fig, "fig5-10_spy_yearly_return", src("SPY", extra=f"Dark bars: losing years. Hatched: {ytd_label()}. 1993 from 29 Jan."))
