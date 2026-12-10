"""Fig 3-01 (1st ed. image2): TSLA closing price. Period extended 2013 -> latest."""
import pandas as pd
from common import *
px = yahoo("TSLA")["Close"].loc["2013-01-01":]
fig, ax = new()
ax.plot(px.index, px, color=INK, lw=0.7)
ax.set_yscale("log")
ax.set_yticks([5, 10, 20, 50, 100, 200, 500]); ax.set_yticklabels(["$5", "$10", "$20", "$50", "$100", "$200", "$500"])
ax.minorticks_off()
d = px.loc["2013-11-05":].index[0]
ax.annotate("Nov 2013: first quarterly\nprofit reported", (d, px.loc[d]), xytext=(d + pd.Timedelta(days=500), px.loc[d] * 0.45),
            fontsize=6, arrowprops=dict(arrowstyle="-", lw=0.5))
ax.set_ylabel("Closing price, split-adjusted (log scale)")
ax.set_title(f"Tesla (TSLA) closing price, 2013–{px.index[-1].year}")
ax.grid(axis="y", color=D3, lw=0.4)
record("fig3-01", first=px.iloc[0], last=px.iloc[-1], max=px.max(), max_date=px.idxmax())
save(fig, "fig3-01_tsla_price", src("TSLA", extra="Prices adjusted for the 2020 (5:1) and 2022 (3:1) splits."))
