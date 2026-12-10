"""Fig 5-31 (1st ed. image36): yearly SPY vs QQQ table (return, Sharpe, max drawdown, alpha, beta).
Better as a native Word table; the CSV is written next to the PNG for that purpose."""
from common import *
t = qqq_vs_spy()
t.round(4).to_csv(OUT / "fig5-31_spy_qqq_yearly_table.csv")
rows = [[str(y), f"{r.spy_ret:.1f}%", f"{r.qqq_ret:.1f}%", f"{r.spy_sharpe:.2f}", f"{r.qqq_sharpe:.2f}",
         f"{r.spy_mdd:.1f}%", f"{r.qqq_mdd:.1f}%", f"{r.alpha:.1f}%", f"{r.beta:.2f}"] for y, r in t.iterrows()]
rows[-1][0] += "*"
cols = ["Year", "SPY\nreturn", "QQQ\nreturn", "SPY\nSharpe", "QQQ\nSharpe", "SPY\nmax DD", "QQQ\nmax DD", "QQQ\nalpha", "QQQ\nbeta"]
fig, ax = new(FULL, 6.6); ax.axis("off")
tb = ax.table(cellText=rows, colLabels=cols, loc="upper center", cellLoc="center")
tb.auto_set_font_size(False); tb.set_fontsize(5.8); tb.scale(1, 1.02)
for (r, c), cell in tb.get_celld().items():
    cell.set_linewidth(0.3)
    if r == 0:
        cell.set_facecolor(D3); cell.set_text_props(weight="bold"); cell.set_height(cell.get_height() * 1.9)
    elif r % 2 == 0:
        cell.set_facecolor("0.95")
fig.suptitle("SPY vs QQQ by calendar year", fontsize=9, y=0.995)
save(fig, "fig5-31_spy_qqq_yearly_table", src("SPY", "QQQ", "^TNX", extra=f"1999 from 10 Mar. *{ytd_label()}. Rf = avg 10-yr yield."))
