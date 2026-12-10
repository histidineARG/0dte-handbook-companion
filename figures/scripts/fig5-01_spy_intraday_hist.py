"""Fig 5-01 (2026 edition, new): SPY open-to-close
return histogram with percentile markers."""
import numpy as np
from common import *
r = spy_returns()
fig, ax = new()
ax.hist(r.intraday.clip(-4, 4), bins=np.arange(-4, 4.01, 0.1), color=D2, edgecolor="white", linewidth=0.3)
pc = {}
for q, ls in [(1, ":"), (10, "--"), (50, "-"), (90, "--"), (99, ":")]:
    v = np.percentile(r.intraday, q); pc[q] = v; ax.axvline(v, color=INK, ls=ls, lw=0.7)
    ax.text(v, ax.get_ylim()[1] * 0.97, f"P{q}\n{v:+.2f}%", fontsize=5.5, ha="center", va="top", backgroundcolor="white")
ax.set_xlabel("SPY open-to-close return (%), clipped at ±4%"); ax.set_ylabel("Number of days")
ax.set_title(f"SPY intraday (open-to-close) returns, 1993–{r.index[-1].year} (n = {len(r):,})")
record("fig5-01", n=len(r), percentiles={str(k): round(v, 3) for k, v in pc.items()})
save(fig, "fig5-01_spy_intraday_hist", src("SPY", "VIX", extra=f"{span(r)}."))
