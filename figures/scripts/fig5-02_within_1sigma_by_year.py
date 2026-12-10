"""Fig 5-02 (2026 edition, new): share of days inside the VIX-implied 1-sigma move, by year,
vs the share inside that year's own realised sigma (shape, not overpricing)."""
from common import *
r = spy_returns(); y = ch5_yearly()
z = r.dropna(subset=["daily"]).copy()
fat = z.groupby(z.index.year).daily.apply(lambda d: ((d - d.mean()).abs() < d.std()).mean() * 100)
fig, ax = new()
ax.plot(y.index, y.pct_days_daily_lt_em, color=INK, marker="o", ms=2.5, label="|daily move| < VIX/√252 (book's test)")
ax.plot(fat.index, fat.values, color=D1, ls="--", marker="s", ms=2, label="|daily move| < that year's own realized σ")
ax.axhline(68.27, color=INK, ls=":", lw=0.8); ax.text(1993.3, 69.3, "Normal distribution: 68.3%", fontsize=6)
ax.set_ylim(55, 100); ax.set_ylabel("% of trading days"); ax.legend(loc="lower right")
ax.set_title("'Inside the expected move' 80% of the time is not overpricing")
record("fig5-02", mean_book_test=y.pct_days_daily_lt_em.mean(), mean_own_sigma=fat.mean())
save(fig, "fig5-02_within_1sigma_by_year", src("SPY", "VIX", extra=f"{ytd_label()}."))
