"""Fig 5-22 (1st ed. image27): gap-up and gap-down days per year. Gap = open more than
0.5% above / below the prior close (book definition)."""
from common import *
r = spy_returns()
g = r.groupby(r.index.year).overnight.agg(up=lambda x: (x > 0.5).sum(), down=lambda x: (x < -0.5).sum())
x = g.index.values
fig, ax = new()
ax.bar(x, g.up, color=D2, edgecolor=INK, lw=0.3, label="Gap up > 0.5%")
ax.bar(x, g.down, bottom=g.up, color=INK, lw=0.3, label="Gap down > 0.5%")
for y in [2002, 2008, 2020, 2022, 2025]:
    if y in g.index:
        ax.text(y, g.loc[y].sum() + 2, str(y), fontsize=5.5, ha="center")
ax.set_ylabel("Days"); ax.set_xticks(range(1993, x[-1] + 1, 3)); ax.legend(loc="upper left", fontsize=6.5)
ax.set_title(f"SPY gap days per year, 1993–{x[-1]}")
record("fig5-22", by_year={int(k): [int(a), int(b)] for k, (a, b) in g.iterrows()}, total_up=int(g.up.sum()), total_down=int(g.down.sum()))
save(fig, "fig5-22_spy_gap_days", src("SPY", extra=f"{ytd_label()}."))
