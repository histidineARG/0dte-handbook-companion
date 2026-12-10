"""Fig 21-01 MODEL (book Figure 11-1): how often the next-day S&P 500 move stayed inside the modeled
implied move, by trend x VIX regime. Public data only; replaces the end-of-day-chain version.

Sample: every S&P 500 session from Oct 1990 (after the 200-day warm-up) to the last session before the
cutoff. Entry at the T-1 close, settled at the T close (close-to-close, overnight gap included).
(a) modeled ATM straddle = Black-Scholes value at the T-1 VIX close, T = 1/252 (about 0.8 sigma);
(b) VIX 1-sigma move = T-1 close x VIX/100 x sqrt(1/252).
Trend: S&P 500 close vs its 200-session average at T-1. VIX terciles of the T-1 VIX close on this sample.
"""
import numpy as np

from common import *
from model_options import MODEL_NOTE, hit_rates, regime_sample

s = regime_sample()
lo, hi = s.attrs["vix_edges"]
cells = [("ALL", "ALL", "All\ndays")] + [(t, v, f"{t.title()}\n{v} VIX") for t in ("bull", "bear")
                                        for v in ("low", "mid", "high")]
h = {}
for t, v, _ in cells:
    g = s if t == "ALL" else s[(s.trend == t) & (s.vix_tercile == v)]
    h[(t, v)] = hit_rates(g)
x = np.arange(len(cells))
a = [h[c[:2]]["inside_straddle"] for c in cells]
b = [h[c[:2]]["inside_1sd"] for c in cells]
fig, ax = new(FULL, 3.2)
ax.bar(x - 0.2, a, 0.4, color=D1, edgecolor=INK, lw=0.3, label="inside the modeled ATM straddle")
ax.bar(x + 0.2, b, 0.4, color=D3, edgecolor=INK, lw=0.3, hatch="///", label="inside the VIX 1σ move")
for i in range(len(cells)):
    ax.text(x[i] - 0.2, a[i] + 1, f"{a[i]:.0f}", ha="center", fontsize=6)
    ax.text(x[i] + 0.2, b[i] + 1, f"{b[i]:.0f}", ha="center", fontsize=6)
ax.axhline(57.5, color=INK, ls=":", lw=0.7)
ax.text(-0.45, 59, "≈58%: fair straddle", fontsize=5.5, ha="left", va="bottom", color=INK,
        bbox=dict(facecolor="white", edgecolor="none", pad=0.5), zorder=6)
ax.set_xticks(x, [f"{c[2]}\nn={h[c[:2]]['n']:,}" for c in cells], fontsize=5.6)
ax.set_ylim(0, 105); ax.set_ylabel("% of sessions")
ax.set_title(f"Next-day S&P 500 move inside the modeled implied move, {s.index[0].year}–{s.index[-1].year}",
             fontsize=8.5, pad=14)
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 0.99), ncol=2, fontsize=6)
from model_options import panel  # noqa: E402
v1 = s.loc["2022-05-16":]
p = panel().reindex(v1.index)
v1d_1sd = (v1.move < p.prev_close * p.v1d_prev / 100 * np.sqrt(1 / 252)).mean() * 100
record("fig21-01m", vix_low_max=lo, vix_mid_max=hi, first=str(s.index[0].date()), last=str(s.index[-1].date()),
       cells={f"{t}_{v}": h[(t, v)] for t, v, _ in cells},
       bull_share_2022_2026=float((s.loc["2022":].trend == "bull").mean() * 100),
       n_2022_2026=int(len(s.loc["2022":])), bear_2022_2026=int((s.loc["2022":].trend == "bear").sum()),
       bear_2022=int((s.loc["2022"].trend == "bear").sum()),
       inside_vix1d_prev_close_1sd_2022_2026=float(v1d_1sd))
fig.tight_layout(rect=(0, 0.08, 1, 1))
save(fig, "fig21-01_regime_hit_rates_model", tight=False, source=
     f"S&P 500 daily data from Yahoo Finance; VIX from Cboe. {MODEL_NOTE} "
     f"Trend: S&P 500 vs 200-day avg at T−1. VIX terciles ≤{lo:.2f} / ≤{hi:.2f}.")
