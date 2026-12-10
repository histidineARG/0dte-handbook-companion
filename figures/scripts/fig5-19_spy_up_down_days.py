"""Fig 5-19 (1st ed. image24): up, down and unchanged days per year (SPY close vs prior close)."""
import pandas as pd
from common import *
r = spy_returns()
c = r.close_chg
g = pd.DataFrame({"up": (c > 0), "down": (c < 0), "flat": (c == 0)}).groupby(r.index.year).sum()
x = g.index.values
share = g.up / g.sum(axis=1) * 100
fig, (ax, ax2) = new(FULL, 3.4, nrows=2, sharex=True, gridspec_kw=dict(height_ratios=[2.2, 1]))
ax.bar(x, g.up, color=D2, edgecolor=INK, lw=0.3, label="Up")
ax.bar(x, g.down, bottom=g.up, color=INK, lw=0.3, label="Down")
ax.bar(x, g.flat, bottom=g.up + g.down, color="white", edgecolor=INK, hatch="....", lw=0.3, label="Unchanged")
ax.set_ylabel("Trading days"); ax.set_ylim(0, 300)
ax.legend(loc="upper center", ncol=3, fontsize=6.5, bbox_to_anchor=(0.5, 1.0))
ax2.plot(x, share, color=INK, marker="o", ms=2.3, lw=0.7)
ax2.axhline(50, color=D1, lw=0.5, ls=":")
ax2.set_ylim(40, 65); pct_fmt(ax2); ax2.set_ylabel("Up days")
ax2.set_xticks(range(1993, x[-1] + 1, 3))
ax.set_title(f"SPY up and down days by year, 1993–{x[-1]}")
full = g.iloc[:-1]
record("fig5-19", min_up_days_full_year=int(full.up.min()), min_year=int(full.up.idxmin()),
          pct_up_range=[round(share.iloc[:-1].min(), 1), round(share.iloc[:-1].max(), 1)], total_up=int(g.up.sum()),
          total_down=int(g.down.sum()))
save(fig, "fig5-19_spy_up_down_days", src("SPY", extra=f"Unadjusted close vs prior close. {ytd_label()}."))
