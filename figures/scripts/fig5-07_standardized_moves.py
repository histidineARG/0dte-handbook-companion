"""Fig 5-07 (2026 edition, new): SPX open-to-close moves in units of the opening VIX1D sigma."""
import numpy as np
from scipy.stats import norm
from common import *
x = spx_vol_panel().loc["2022-05-16":].dropna(subset=["sig_v1d_open", "r_oc"])
zz = (x.r_oc / x.sig_v1d_open).clip(-5, 5)
fig, ax = new()
ax.hist(zz, bins=np.arange(-5, 5.01, 0.2), density=True, color=D2, edgecolor="white", lw=0.3, label="SPX open-to-close ÷ VIX1D-implied σ")
g = np.linspace(-5, 5, 400); ax.plot(g, norm.pdf(g), color=INK, label="Standard normal (if VIX1D were exact)")
ax.set_xlabel("Move in units of the opening VIX1D 1-σ"); ax.set_ylabel("Density"); ax.legend(fontsize=6)
inside, beyond2 = (zz.abs() < 1).mean() * 100, (zz.abs() > 2).mean() * 100
ax.set_title(f"Peaked middle, fat tails: {inside:.0f}% inside 1σ, {beyond2:.1f}% beyond 2σ")
record("fig5-07", pct_inside_1sd=inside, pct_beyond_2sd=beyond2, n=len(zz))
save(fig, "fig5-07_standardized_moves", src("^GSPC", "VIX1D", extra=f"{span(x)}, n = {len(zz):,}."))
