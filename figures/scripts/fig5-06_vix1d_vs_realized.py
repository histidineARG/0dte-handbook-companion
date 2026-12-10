"""Fig 5-06 (2026 edition, new): VIX1D at the open vs realised SPX open-to-close vol, monthly."""
import pandas as pd
from common import *
v = vix1d_monthly()
fig, ax = new()
ax.plot(v.index, v.implied_vix1d_open, color=INK, marker="o", ms=2, label="VIX1D at the open (implied, RMS)")
ax.plot(v.index, v.realized_oc, color=D1, ls="--", marker="s", ms=2, label="Realized SPX open-to-close vol")
ax.axvline(pd.Timestamp("2023-04-24"), color=D1, ls=":", lw=0.7)
ax.text(pd.Timestamp("2023-05-10"), 30, "VIX1D launch\n2023-04-24", fontsize=6)
ax.set_ylabel("Annualized vol, business-day basis (%)"); ax.legend(loc="upper center", bbox_to_anchor=(0.45, 1.0))
ax.set_title(f"One-day implied vs realized vol, monthly, 2022–{v.index[-1].year}")
record("fig5-06", mean_implied=v.implied_vix1d_open.mean(), mean_realized=v.realized_oc.mean(),
          pct_months_implied_gt=(v.implied_vix1d_open > v.realized_oc).mean() * 100)
save(fig, "fig5-06_vix1d_vs_realized", src("^GSPC", "VIX1D", extra="Pre-launch VIX1D values are Cboe back-calculations."))
