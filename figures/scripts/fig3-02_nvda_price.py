"""Fig 3-02 (1st ed. image3): NVDA closing price. Period extended 2017 -> latest."""
import pandas as pd
from common import *
px = yahoo("NVDA")["Close"].loc["2017-01-01":]
fig, ax = new()
ax.plot(px.index, px, color=INK, lw=0.7)
ax.set_yscale("log")
ticks = [2, 5, 10, 20, 50, 100, 200]
ax.set_yticks(ticks); ax.set_yticklabels([f"${t}" for t in ticks]); ax.minorticks_off()
for d, t in [("2022-11-30", "Nov 2022:\nChatGPT launch"), ("2024-06-10", "Jun 2024:\n10-for-1 split")]:
    d = px.loc[d:].index[0]
    ax.annotate(t, (d, px.loc[d]), xytext=(d - pd.Timedelta(days=1000), px.loc[d] * (2.2 if d.year < 2024 else 0.9)), fontsize=6,
                arrowprops=dict(arrowstyle="-", lw=0.5))
ax.set_ylabel("Closing price, split-adjusted (log scale)")
ax.set_title(f"NVIDIA (NVDA) closing price, 2017–{px.index[-1].year}")
ax.grid(axis="y", color=D3, lw=0.4)
record("fig3-02", first=px.iloc[0], last=px.iloc[-1], multiple=px.iloc[-1] / px.iloc[0])
save(fig, "fig3-02_nvda_price", src("NVDA", extra="Prices adjusted for the 2021 (4:1) and 2024 (10:1) splits."))
