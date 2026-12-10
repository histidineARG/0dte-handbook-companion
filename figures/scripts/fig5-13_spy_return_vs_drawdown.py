"""Fig 5-13 (1st ed. image18): SPY yearly return vs that year's max drawdown."""
import numpy as np
from common import *
t = yearly_table("SPY"); last = t.index[-1]
x = np.array(t.index)
fig, ax = new()
ax.bar(x, t.ret, width=0.75, color=D2, edgecolor=INK, lw=0.3, label="Total return")
ax.bar(x, t.mdd, width=0.75, color="white", edgecolor=INK, hatch="//////", lw=0.3, label="Max drawdown within the year")
ax.axhline(0, color=INK, lw=0.5)
m = t.loc[:last - 1].mdd
ax.text(0.01, 0.03, f"Full years: average drawdown {m.mean():.1f}%, median {m.median():.1f}%,\nworst {m.min():.1f}% ({int(m.idxmin())})",
        transform=ax.transAxes, ha="left", fontsize=6.3)
pct_fmt(ax); ax.set_xticks(range(1993, last + 1, 3))
ax.legend(loc="upper left", fontsize=6.5, ncol=2)
ax.set_ylim(-62, 55)
ax.set_title(f"SPY: yearly return and max drawdown, 1993–{last}")
record("fig5-13", mean_mdd=m.mean(), median_mdd=m.median(), worst=m.min(), worst_year=int(m.idxmin()),
          mdd={int(k): round(v, 2) for k, v in t.mdd.items()})
save(fig, "fig5-13_spy_return_vs_drawdown", src("SPY", extra=f"Adjusted close. {ytd_label()}."))
