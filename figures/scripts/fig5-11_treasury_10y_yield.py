"""Fig 5-11 (1st ed. image16): 10-year U.S. Treasury yield, daily, 1962 -> latest."""
from common import *
y = ten_year_yield()
fig, ax = new()
ax.plot(y.index, y, color=INK, lw=0.5)
mx = y.idxmax(); mn = y.loc["2000":].idxmin()
ax.annotate(f"{y[mx]:.2f}% ({mx:%b %Y})", (mx, y[mx]), xytext=(15, -5), textcoords="offset points", fontsize=6)
ax.annotate(f"{y[mn]:.2f}% ({mn:%b %Y})", (mn, y[mn]), xytext=(-95, 22), textcoords="offset points", fontsize=6,
            arrowprops=dict(arrowstyle="-", lw=0.4))
r = y.loc["2023":]; rm = r.idxmax()
ax.annotate(f"{y.iloc[-1]:.2f}% latest\n(peak since 2023: {r.max():.2f}%, {rm:%b %Y})", (y.index[-1], y.iloc[-1]),
            xytext=(-120, 45), textcoords="offset points", fontsize=6, arrowprops=dict(arrowstyle="-", lw=0.4))
pct_fmt(ax, decimals=0); ax.set_ylabel("Yield"); ax.set_ylim(0, None)
ax.set_title(f"10-year U.S. Treasury yield, {y.index[0].year}–{y.index[-1].year}")
ax.grid(axis="y", color=D3, lw=0.4)
record("fig5-11", max=y.max(), max_date=mx, min_since_2000=y[mn], min_date=mn, latest=y.iloc[-1],
          max_since_2023=r.max(), max_since_2023_date=rm)
save(fig, "fig5-11_treasury_10y_yield", src("^TNX", extra="Cboe 10-year Treasury yield index (TNX), daily close."))
