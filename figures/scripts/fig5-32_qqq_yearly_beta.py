"""Fig 5-32 (1st ed. image37): QQQ beta vs SPY, each calendar year (daily returns)."""
from common import *
t = qqq_vs_spy()
fig, ax = new()
ax.plot(t.index, t.beta, color=INK, marker="o", ms=2.5)
ax.axhline(1, color=D1, ls=":", lw=0.6)
full = t.iloc[:-1]
ax.axhline(full.beta.mean(), color=D2, ls="--", lw=0.6)
ax.text(2009.5, full.beta.mean() + 0.03, f"mean of full years {full.beta.mean():.2f}", fontsize=6, ha="left", color=D1)
for y in [full.beta.idxmax(), full.beta.idxmin()]:
    ax.annotate(f"{y}: {t.beta[y]:.2f}", (y, t.beta[y]), xytext=(6, 0), textcoords="offset points", fontsize=6)
ax.set_ylabel("Beta vs SPY"); ax.set_xticks(range(1999, t.index[-1] + 1, 3))
ax.set_title(f"QQQ yearly beta vs SPY, 1999–{t.index[-1]}")
record("fig5-32", mean=full.beta.mean(), max=full.beta.max(), max_year=int(full.beta.idxmax()),
          min=full.beta.min(), min_year=int(full.beta.idxmin()), latest=t.beta.iloc[-1])
save(fig, "fig5-32_qqq_yearly_beta", src("SPY", "QQQ", extra=f"Beta from daily total returns within each year. {ytd_label()}."))
