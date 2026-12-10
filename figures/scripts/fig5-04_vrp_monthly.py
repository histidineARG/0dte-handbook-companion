"""Fig 5-04 (2026 edition, new): volatility risk premium (VIX minus forward realised vol), monthly."""
import pandas as pd
from common import *
m = spx_vol_panel().dropna(subset=["vix", "rv21_fwd"])
vrp = (m.vix - m.rv21_fwd).resample("ME").mean()
fig, ax = new()
ax.bar(vrp.index, vrp.clip(lower=0), width=25, color=D2, label="Implied > realized (seller earns)")
ax.bar(vrp.index, vrp.clip(upper=0), width=25, color=INK, label="Realized > implied (seller loses)")
ax.axhline(0, color=INK, lw=0.5); ax.set_ylabel("VIX minus realized vol (vol points)")
ax.legend(loc="lower left"); ax.set_title("Volatility risk premium: usually positive, sometimes violent")
for d, t in [("2008-10-15", "2008"), ("2020-02-28", "2020"), ("2025-03-31", "Apr 2025")]:
    v = vrp.loc[d[:7]].iloc[0]
    ax.annotate(t, (pd.Timestamp(d), v), xytext=(pd.Timestamp(d) + pd.Timedelta(days=500), v + 3), fontsize=6,
                arrowprops=dict(arrowstyle="-", lw=0.5))
record("fig5-04", pct_months_positive=(vrp > 0).mean() * 100, median=vrp.median(), min=vrp.min(), min_month=vrp.idxmin())
save(fig, "fig5-04_vrp_monthly", src("^GSPC", "VIX", extra="Monthly mean of daily VIX − forward 21-day realized vol."))
