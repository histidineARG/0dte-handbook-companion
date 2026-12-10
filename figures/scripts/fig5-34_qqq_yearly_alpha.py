"""Fig 5-34 (1st ed. image39): QQQ yearly alpha vs SPY. alpha = Rq - [Rf + beta (Rspy - Rf)]."""
from common import *
t = qqq_vs_spy(); full = t.iloc[:-1]
fig, ax = new()
bars = ax.bar(t.index, t.alpha, color=[INK if a < 0 else D2 for a in t.alpha], edgecolor=INK, lw=0.3, width=0.75)
bars[-1].set_hatch("////"); bars[-1].set_facecolor("white")
ax.axhline(0, color=INK, lw=0.5)
for y in full.alpha.abs().nlargest(4).index:
    ax.text(y, t.alpha[y] + (1.5 if t.alpha[y] > 0 else -1.5), f"{t.alpha[y]:.0f}", fontsize=5.5, ha="center",
            va="bottom" if t.alpha[y] > 0 else "top")
pct_fmt(ax); ax.set_ylabel("Alpha (percentage points)"); ax.set_xticks(range(1999, t.index[-1] + 1, 3))
ax.set_title(f"QQQ yearly alpha vs SPY, 1999–{t.index[-1]} (mean of full years {full.alpha.mean():.1f}%)")
pos = full.alpha[full.alpha > 0].sort_values(ascending=False)
record("fig5-34", mean=full.alpha.mean(), median=full.alpha.median(), max=full.alpha.max(), max_year=int(full.alpha.idxmax()),
          min=full.alpha.min(), min_year=int(full.alpha.idxmin()), share_from_top3=pos.head(3).sum() / full.alpha.sum(),
          mean_ex_top3=full.alpha.drop(pos.head(3).index).mean(), top3=[int(i) for i in pos.head(3).index])
save(fig, "fig5-34_qqq_yearly_alpha", src("SPY", "QQQ", "^TNX", extra=f"Rf = avg 10-yr yield. 1999 from 10 Mar. Hatched: {ytd_label()}."))
