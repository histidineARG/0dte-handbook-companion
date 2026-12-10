"""Fig 5-25 (1st ed. image30): VIX daily close, 1990 -> latest."""
from common import *
v = cboe("VIX")["Close"]
fig, ax = new()
ax.plot(v.index, v, color=INK, lw=0.45)
import pandas as pd
for d, lab, tx, ty in [("2008-11-20", "Nov 2008", "2001-06-01", 84), ("2020-03-16", "Mar 2020", "2013-01-01", 87),
                       ("2024-08-05", "Aug 2024", "2015-06-01", 66), ("2025-04-08", "Apr 2025", "2023-06-01", 75)]:
    d = v.loc[d:].index[0]
    ax.annotate(f"{lab}: {v[d]:.1f}", (d, v[d]), xytext=(pd.Timestamp(tx), ty), fontsize=5.8,
                arrowprops=dict(arrowstyle="-", lw=0.4, color=D1))
ax.axhline(v.mean(), color=D1, ls="--", lw=0.6); ax.text(1.0, v.mean(), f" mean\n {v.mean():.1f}", fontsize=6, color=D1, transform=ax.get_yaxis_transform(), va="center", clip_on=False)
ax.set_ylabel("VIX close"); ax.set_ylim(0, 92)
ax.set_title(f"VIX daily close, {v.index[0].year}–{v.index[-1].year}")
record("fig5-25", mean=v.mean(), median=v.median(), max=v.max(), max_date=v.idxmax(), min=v.min(), min_date=v.idxmin(),
          mean_2023_on=v.loc["2023":].mean(), median_2023_on=v.loc["2023":].median())
save(fig, "fig5-25_vix_daily_close", src("VIX"))
