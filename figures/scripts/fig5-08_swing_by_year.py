"""Fig 5-08 (2026 edition, new): typical SPY intraday range by year."""
from common import *
y = ch5_yearly()
fig, ax = new()
ax.bar(y.index, y.median_swing_pct, color=D2, edgecolor=INK, lw=0.3, label="Median high-low swing")
ax.plot(y.index, y.median_abs_intraday_pct, color=INK, marker="o", ms=2, label="Median |open-to-close|")
ax.set_ylabel("% of open"); ax.legend(); ax.set_title(f"SPY: typical intraday range by year, 1993–{y.index[-1]}")
record("fig5-08", latest_median_swing=y.median_swing_pct.iloc[-1])
save(fig, "fig5-08_swing_by_year", src("SPY", extra=f"{ytd_label()}."))
