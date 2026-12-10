"""Fig 7-02 (2026 edition, new): expiry P/L in sigma units, iron fly vs ~10-delta iron condor,
fair-value credits under a normal (Bachelier) model."""
import numpy as np
from scipy.stats import norm as N
from common import *
sd = np.linspace(-3, 3, 601)
def pay(ks, kl, cr): return cr - (np.clip(-ks - sd, 0, kl - ks) + np.clip(sd - ks, 0, kl - ks))
def cr(ks, kl):
    f = lambda k: N.pdf(k) - k * (1 - N.cdf(k)); return 2 * (f(ks) - f(kl))
fig, ax = new()
c1, c2 = cr(0, 1.5), cr(1.28, 1.8)
ax.plot(sd, pay(0, 1.5, c1), color=INK, label=f"Iron fly ±1.5σ wings: credit {c1:.2f}σ, BE ±{c1:.2f}σ")
ax.plot(sd, pay(1.28, 1.8, c2), color=D1, ls="--", label=f"Iron condor 1.28σ/1.8σ: credit {c2:.2f}σ, BE ±{1.28+c2:.2f}σ")
ax.fill_between(sd, -1.6, 0.8, where=np.abs(sd) < 1, color="0.9", zorder=0); ax.text(0.55, -1.5, "±1σ band", ha="center", fontsize=6)
ax.axhline(0, color=INK, lw=0.5); ax.set_xlabel("Underlying move at expiry (σ units)"); ax.set_ylabel("P/L (σ units)")
ax.set_ylim(-1.6, 0.8); ax.legend(fontsize=6, loc="lower center")
ax.set_title("Expiry P/L: narrow, rich fly vs wide, thin condor")
save(fig, "fig7-02_fly_vs_condor_payoff", "Fair-value credits under a normal model; real credits differ with skew and costs.")
