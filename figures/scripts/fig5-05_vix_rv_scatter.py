"""Fig 5-05 (2026 edition, new): every day's VIX vs the realised vol of the next 21 days."""
from common import *
m = spx_vol_panel().dropna(subset=["vix", "rv21_fwd"])
fig, ax = new(FULL, FULL * 0.75)
ax.scatter(m.vix, m.rv21_fwd, s=1.2, color=D1, alpha=0.5, rasterized=True, lw=0)
lim = [5, 90]; ax.plot(lim, lim, color=INK, lw=0.8); ax.text(62, 66, "implied = realized", fontsize=6, rotation=35)
ax.set_xlim(lim); ax.set_ylim(0, 110); ax.set_xlabel("VIX at close (%)"); ax.set_ylabel("Realized vol, next 21 days (%)")
share = (m.vix ** 2 > m.rv21_fwd ** 2).mean() * 100
ax.set_title(f"Points below the line: implied variance > realized ({share:.0f}% of days)")
record("fig5-05", pct_implied_gt_realized=share, n=len(m))
save(fig, "fig5-05_vix_rv_scatter", src("^GSPC", "VIX", extra=f"{m.index[0]:%Y-%m} to {m.index[-1]:%Y-%m}."))
