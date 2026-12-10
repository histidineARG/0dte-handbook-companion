"""Fig 5-16 (1st ed. image21): SPY monthly return by calendar month (seasonality)."""
from common import *
m = monthly_returns("SPY")
names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
data = [m[m.index.month == i] for i in range(1, 13)]
fig, ax = new(FULL, 3.1)
ax.boxplot(data, tick_labels=names, widths=0.6, patch_artist=True,
           flierprops=dict(marker="o", ms=2, mfc="none", mec=D1, mew=0.5),
           medianprops=dict(color=INK, lw=1.1), boxprops=dict(facecolor=D3, lw=0.5),
           whiskerprops=dict(lw=0.5), capprops=dict(lw=0.5))
means = [d.mean() for d in data]
ax.plot(range(1, 13), means, "D", ms=3, color=INK, label="Mean")
ax.axhline(0, color=D1, lw=0.4)
pct_fmt(ax); ax.set_ylabel("Monthly total return"); ax.legend(loc="lower left", fontsize=6.5)
rank = sorted(zip(means, names), reverse=True)
ax.set_title(f"SPY return by calendar month, {m.index[0]:%Y}–{m.index[-1]:%Y}")
record("fig5-16", mean_by_month={n: round(v, 3) for v, n in zip(means, names)},
          median_by_month={n: round(d.median(), 3) for d, n in zip(data, names)},
          pct_up_by_month={n: round((d > 0).mean() * 100, 1) for d, n in zip(data, names)},
          top3=[n for _, n in rank[:3]], bottom3=[n for _, n in rank[-3:]], n_years=[len(d) for d in data])
save(fig, "fig5-16_spy_seasonality_box", src("SPY", extra=f"Best mean months: {', '.join(f'{n} {v:+.2f}%' for v, n in rank[:3])}."))
