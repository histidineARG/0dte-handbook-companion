"""Fig 23-02 MODEL (book Figure 13-5): share of delta-targeted same-day SPX strikes that finished in the money
at the close. Strike = the Black-Scholes strike at each target delta, chosen at the open with the VIX1D open
as volatility (T = 1/252); in the money = S&P 500 close beyond the strike (Yahoo ^GSPC).
2022 (from 16 May 2022) vs 2024-01-02 to the cutoff. Also records the interpolated delta with a 10% realised
ITM rate (book Table 13-5). Public data only; option strikes are modeled, the outcomes are real closes."""
from common import *
from model_options import DELTAS, MODEL_NOTE, delta_for_itm, itm_table, same_day_strikes

t = same_day_strikes()
tab = itm_table(t)
fig, axes = new(FULL, 2.9, ncols=2, sharey=True)
for ax, cp, ttl in ((axes[0], "p", "Puts"), (axes[1], "c", "Calls")):
    ax.plot([0, 0.32], [0, 32], color=D2, ls=":", lw=0.7, label="ITM rate = delta")
    for per, mk, col in (("2022", "o", D1), ("2024–2026", "s", INK)):
        g = tab[(tab.period == per) & (tab.right == cp)].sort_values("delta")
        ax.plot(g.delta, g.itm_pct, marker=mk, ms=3.5, color=col, label=per)
    ax.set_title(ttl, fontsize=8); ax.set_xlabel("Target |delta|"); ax.set_xticks(DELTAS)
    ax.set_xlim(0, 0.32); ax.set_ylim(0, 42)
axes[0].set_ylabel("Finished in the money (%)"); axes[0].legend(fontsize=6)
fig.suptitle("Modeled delta vs realised ITM frequency, same-day SPX strikes", fontsize=9)
d10 = delta_for_itm(tab, 10.0)
n = t.dropna(subset=["period"]).groupby("period").date.nunique().to_dict()
record("fig23-02m", sessions=n, table=tab.round(4).to_dict(orient="records"),
       delta_for_10pct_itm=d10.round(4).to_dict(orient="records"))
fig.tight_layout(rect=(0, 0.08, 1, 1))
save(fig, "fig23-02_delta_itm_calibration_model", tight=False, source=
     f"S&P 500 open/close from Yahoo Finance; VIX1D from Cboe. {MODEL_NOTE} Research finding, not a "
     f"recommendation; sessions: 2022 n={n.get('2022', 0)}, 2024–2026 n={n.get('2024–2026', 0)}.")
