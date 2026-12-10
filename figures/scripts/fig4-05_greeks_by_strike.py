"""Fig 4-05: REPLACEMENT for 1st ed. image9 (thinkorswim option-chain screenshot with Greeks).
Black-Scholes Greeks across strikes for a 1-day SPY option. Example inputs taken from the
screenshot in the 1st edition: SPY $454.61, 1 day to expiry, IV 14.17% (the chain header).
Rate set to 5% (approx. Nov 2023 T-bill). Illustrative, not a live chain."""
import numpy as np
from common import *
S, T, IV, R = 454.61, 1 / 365, 0.1417, 0.05
K = np.linspace(446, 463, 341)
fig, axs = new(FULL, 3.6, nrows=2, ncols=2, sharex=True)
names = ["Delta", "Gamma", "Theta ($/share per day)", "Vega ($/share per vol point)"]
for cp, ls, lab in [("c", "-", "Call"), ("p", "--", "Put")]:
    g = bs_greeks(S, K, T, IV, cp, R)
    for ax, v in zip(axs.flat, g):
        ax.plot(K, v, color="black", ls=ls, lw=1.0, label=lab)
for ax, n in zip(axs.flat, names):
    ax.set_title(n, fontsize=7.5); ax.axvline(S, color=D2, lw=0.6, ls=":")
    ax.axhline(0, color=D3, lw=0.5)
for ax in axs[1]:
    ax.set_xlabel("Strike ($)")
axs[0, 0].legend(fontsize=6, loc="center right")
axs[0, 0].text(S, 0.5, " spot", fontsize=6, color=D1)
fig.suptitle("Option Greeks by strike, 1 day to expiry (Black-Scholes)", fontsize=9)
tab = {int(k): [round(float(x), 3) for x in bs_greeks(S, k, T, IV, "c", R)] for k in range(452, 458)}
record("fig4-05", S=S, T_days=1, iv=IV, r=R, call_greeks_by_strike=tab)
save(fig, "fig4-05_greeks_by_strike", "Example inputs from the 1st-edition screenshot: SPY $454.61, IV 14.17%, 1 day, r = 5%. Model values, not quotes.")
