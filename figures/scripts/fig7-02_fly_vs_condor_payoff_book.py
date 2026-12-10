"""Fig 7-1 as printed in the 2026 edition: expiry P/L of an iron butterfly and an iron condor under a normal model,
in sigma units (monochrome print layout, legend below the plot).

Same payoff as fig7-02_fly_vs_condor_payoff.py. Fair-value credits for a normal model of the expiry move:
  call(k) = phi(k) - k * (1 - Phi(k))        (value of a call struck k sigma away, in sigma units)
  iron butterfly, wings +-1.5 sigma:   credit = sqrt(2/pi) - 2 call(1.5)               = 0.74 sigma
  iron condor, shorts +-1.28 sigma, wings +-1.8 sigma:   credit = 2 (call(1.28) - call(1.8)) = 0.07 sigma
No data download, no network.

Output: figures/out/fig7-02_fly_vs_condor_payoff_book.png and .svg
(run: python figures/scripts/fig7-02_fly_vs_condor_payoff_book.py)
"""
import math
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parents[1] / "out"
OUT.mkdir(parents=True, exist_ok=True)

phi = lambda x: math.exp(-x * x / 2) / math.sqrt(2 * math.pi)
surv = lambda x: math.erfc(x / math.sqrt(2)) / 2
call = lambda x: phi(x) - x * surv(x)
fly = math.sqrt(2 / math.pi) - 2 * call(1.5)
condor = 2 * (call(1.28) - call(1.8))
assert round(fly, 2) == .74 and round(condor, 2) == .07

# The printed figure was rendered after the diagram scripts, which set these defaults for the whole session.
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "svg.fonttype": "none", "text.parse_math": False})
x = np.linspace(-3, 3, 1201)
a = fly - np.minimum(np.abs(x), 1.5)
b = condor - np.minimum(np.maximum(np.abs(x) - 1.28, 0), .52)
fig, ax = plt.subplots(figsize=(6.2, 4.1))
ax.plot(x, a, "k-", lw=1.8, label="Iron butterfly: wings ±1.50σ; credit 0.74σ")
ax.plot(x, b, color=".3", ls="--", lw=1.8, label="Iron condor: shorts ±1.28σ, wings ±1.80σ; credit 0.07σ")
ax.axhline(0, color=".45", lw=.7)
ax.set(xlabel="Underlying move at expiry (σ units)", ylabel="Expiry P/L (σ units)",
       title="Iron butterfly and iron condor: normal-model expiry payoff")
ax.tick_params(labelsize=9)
ax.title.set_fontsize(10)
ax.spines[["top", "right"]].set_visible(False)
fig.subplots_adjust(bottom=.32, top=.88, left=.12, right=.98)
fig.legend(loc="lower center", bbox_to_anchor=(.5, .085), fontsize=8, frameon=False)
fig.text(.02, .025, "Fair-value normal-model credits; excludes skew, trading costs and execution effects.", fontsize=7)
for ext in ("png", "svg"):
    fig.savefig(OUT / f"fig7-02_fly_vs_condor_payoff_book.{ext}", dpi=300, facecolor="white")
plt.close(fig)
print("saved", OUT / "fig7-02_fly_vs_condor_payoff_book.png")
