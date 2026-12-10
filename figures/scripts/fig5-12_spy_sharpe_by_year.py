"""Fig 5-12 (1st ed. image17): SPY Sharpe ratio by calendar year.
Sharpe = (year total return - average 10-yr yield) / annualised stdev of daily returns."""
from common import *
t = yearly_table("SPY"); last = t.index[-1]
fig, ax = new()
bars = ax.bar(t.index, t.sharpe, color=[INK if s < 0 else D2 for s in t.sharpe], width=0.75, edgecolor=INK, lw=0.3)
bars[-1].set_hatch("////"); bars[-1].set_facecolor("white")
ax.axhline(0, color=INK, lw=0.5); ax.axhline(1, color=D1, ls=":", lw=0.6)
ax.text(1.0, 1.0, " Sharpe = 1", fontsize=6, color=D1, transform=ax.get_yaxis_transform(), va="center", clip_on=False)
m = t.loc[:last - 1].sharpe.mean()
ax.set_ylabel("Sharpe ratio"); ax.set_xticks(range(1993, last + 1, 3))
ax.set_title(f"SPY yearly Sharpe ratio, 1993–{last} (average of full years {m:.2f})")
record("fig5-12", mean_full_years=m, max=t.sharpe.max(), max_year=int(t.sharpe.idxmax()),
          min=t.sharpe.min(), min_year=int(t.sharpe.idxmin()), values={int(k): round(v, 3) for k, v in t.sharpe.items()})
save(fig, "fig5-12_spy_sharpe_by_year", src("SPY", "^TNX", extra=f"Risk-free = average 10-yr yield. Hatched: {ytd_label()}."))
