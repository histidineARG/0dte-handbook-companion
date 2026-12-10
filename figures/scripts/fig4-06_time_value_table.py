"""Fig 4-06: REPLACEMENT for 1st ed. image11 (thinkorswim chain, SPY 420 strike, 0-4 DTE).
Re-typesets the quotes printed in that screenshot (23 Oct 2023, SPY $421.19) and splits each
mark into intrinsic and time value. Values are the 1st-edition screenshot's, not re-sourced."""
from common import *
S, K = 421.19, 420
rows = [("23 Oct 23", 0, 2.610, 1.660), ("24 Oct 23", 1, 3.435, 2.420), ("25 Oct 23", 2, 4.040, 2.960),
        ("26 Oct 23", 3, 4.660, 3.410), ("27 Oct 23", 4, 5.145, 3.825)]
cells = []
for exp, dte, c, p in rows:
    ci = max(S - K, 0); pi = max(K - S, 0)
    cells.append([exp, dte, f"{c:.3f}", f"{ci:.2f}", f"{c-ci:.3f}", f"{p:.3f}", f"{pi:.2f}", f"{p-pi:.3f}"])
cols = ["Expiration", "DTE", "Call\nmark", "Call\nintrinsic", "Call\ntime value", "Put\nmark", "Put\nintrinsic", "Put\ntime value"]
fig, ax = new(FULL, 2.2); ax.axis("off")
t = ax.table(cellText=cells, colLabels=cols, loc="center", cellLoc="center")
t.auto_set_font_size(False); t.set_fontsize(6.8); t.scale(1, 1.9)
for (r, c), cell in t.get_celld().items():
    cell.set_linewidth(0.4)
    if r == 0:
        cell.set_facecolor(D3); cell.set_text_props(weight="bold")
    if c in (4, 7) and r > 0:
        cell.set_facecolor("0.93")
fig.suptitle(f"SPY ${K} strike, 0–4 DTE, 23 Oct 2023 (SPY ${S})", fontsize=9, y=0.97)
record("fig4-06", rows=cells)
save(fig, "fig4-06_time_value_table", "Marks transcribed from the 1st-edition thinkorswim screenshot (mid of bid/ask).")
