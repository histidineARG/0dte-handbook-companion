"""Fig 5-28 (1st ed. image33): distribution of VIX daily closes (box plot), plus 2023-on."""
from common import *
v = cboe("VIX")["Close"]
sets = [(f"{v.index[0].year}–{v.index[-1].year}", v), (f"2023–{v.index[-1].year}", v.loc["2023":])]
fig, ax = new(FULL, 2.4)
ax.boxplot([s for _, s in sets][::-1], vert=False, widths=0.5, patch_artist=True, tick_labels=[n for n, _ in sets][::-1],
           flierprops=dict(marker="o", ms=2, mfc="none", mec=D1, mew=0.4), medianprops=dict(color=INK, lw=1.2),
           boxprops=dict(facecolor=D3, lw=0.6), whiskerprops=dict(lw=0.6), capprops=dict(lw=0.6))
for i, (n, s) in enumerate(sets[::-1], start=1):
    ax.text(s.max(), i + 0.3, f"mean {s.mean():.1f} · median {s.median():.1f} · IQR {s.quantile(.25):.1f}–{s.quantile(.75):.1f}",
            fontsize=6, ha="right")
ax.set_xlabel("VIX close"); ax.set_title("VIX: most days are calm, the tail is long")
record("fig5-28", **{n: dict(mean=round(s.mean(), 2), median=round(s.median(), 2), q1=round(s.quantile(.25), 2),
                                q3=round(s.quantile(.75), 2)) for n, s in sets})
save(fig, "fig5-28_vix_box", src("VIX", extra="Box = middle 50%; whiskers 1.5×IQR; circles = outliers."))
