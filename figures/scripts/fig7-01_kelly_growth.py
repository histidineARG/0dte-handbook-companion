"""Fig 7-01 (2026 edition, new): expected log growth vs bet size for model-priced 0DTE SPX
iron fly / iron condor (Black-Scholes at the VIX1D open, held to the close, $0.10/leg)."""
import numpy as np
from common import *
fig, ax = new()
out = {}
for (name, (ks, kl)), ls, col, lab in zip(KELLY_CASES.items(), ["-", "--"], [INK, D1],
                                         ["Iron fly, wings ±1.5σ", "Iron condor, shorts ±1.28σ (~10Δ), wings ±1.8σ"]):
    R = structure_R(ks, kl)
    fs, gg, fk = kelly_curve(R); ok = np.isfinite(gg)
    ax.plot(fs[ok] * 100, gg[ok] * 100, ls=ls, color=col, label=lab)
    for f, mk in [(fk, "o"), (fk / 2, "s"), (fk / 4, "^")]:
        ax.plot(f * 100, np.interp(f, fs[ok], gg[ok]) * 100, mk, color=col, ms=3.5)
    out[name] = dict(kelly=fk, win_rate=(R > 0).mean() * 100, mean_R=R.mean() * 100, n=len(R))
ax.axhline(0, color=INK, lw=0.5); ax.set_xlim(0, 80); ax.set_ylim(-1.5, 1.2)
ax.set_xlabel("Fraction of account put at max risk per trade (%)"); ax.set_ylabel("Expected log growth per trade (%)")
ax.set_title("Growth vs bet size (● full, ■ half, ▲ quarter Kelly)")
ax.legend(loc="lower left", fontsize=6)
record("fig7-01", **out)
save(fig, "fig7-01_kelly_growth", "Model: Black-Scholes at VIX1D open, held to close, $0.10/leg cost. Illustration only, not real fills. " + src("^GSPC", "VIX1D"))
