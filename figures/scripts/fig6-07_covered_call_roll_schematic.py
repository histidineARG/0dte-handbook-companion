"""Fig 6-07: REPLACEMENT for 1st ed. images 48-50 (thinkorswim order tickets for a covered call,
a roll out (calendar) and a roll up-and-out (diagonal)). A broker-neutral schematic: strike vs
expiration, with the order legs from the screenshots typeset beside each arrow.
Leg prices are the ones shown in the 1st-edition screenshots (Nov 2023)."""
import matplotlib.patches as mp
from common import *
fig, (ax, axt) = new(FULL, 3.3, ncols=2, gridspec_kw=dict(width_ratios=[1.05, 1]))
# left: strike / expiry grid
ax.set_xlim(-0.5, 1.7); ax.set_ylim(433.8, 437.8)
ax.set_xticks([0, 1]); ax.set_xticklabels(["Tue 7 Nov 23\n(expiring today)", "Wed 8 Nov 23\n(next day)"], fontsize=6)
ax.set_ylabel("Call strike ($)"); ax.set_yticks([434, 435, 436, 437])
ax.grid(color=D3, lw=0.4)
def dot(x, y, lab, filled=True, dy=0.15):
    ax.plot(x, y, "o", ms=7, mfc=INK if filled else "white", mec=INK, zorder=4)
    ax.text(x, y + dy, lab, fontsize=6, ha="center", va="bottom" if dy > 0 else "top")
dot(0, 436, "A  short 436 call", dy=-0.15)
dot(1, 436, "B  roll out", False)
dot(1, 437, "C  roll up and out", False)
for (x2, y2), ls in [((1, 436), "-"), ((1, 437), "--")]:
    ax.add_patch(mp.FancyArrowPatch((0.06, 436), (x2 - 0.07, y2), arrowstyle="-|>", mutation_scale=8, lw=0.8, ls=ls, color=INK))
ax.axhline(434.18, color=D1, ls=":", lw=0.7); ax.text(1.65, 434.25, "SPY close ≈ $434.18", fontsize=6, ha="right", color=D1)
ax.set_title("Rolling a covered call", fontsize=8)
# right: legs
axt.axis("off")
blocks = [
    ("A  Open: covered call (net debit $434.18)", ["BUY  +100  SPY shares", "SELL −1  SPY 7 Nov 23  436 call"]),
    ("B  Roll out: calendar (net credit $0.50)", ["BUY  +1  SPY 7 Nov 23  436 call (close)", "SELL −1  SPY 8 Nov 23  436 call (open)"]),
    ("C  Roll up and out: diagonal (credit $0.07)", ["BUY  +1  SPY 7 Nov 23  436 call (close)", "SELL −1  SPY 8 Nov 23  437 call (open)"]),
]
y = 0.97
for head, legs in blocks:
    axt.text(0.0, y, head, fontsize=6.5, weight="bold", va="top", transform=axt.transAxes); y -= 0.085
    for leg in legs:
        axt.text(0.04, y, leg, fontsize=6.2, va="top", family="DejaVu Sans Mono", transform=axt.transAxes); y -= 0.075
    y -= 0.06
axt.text(0.0, y, "Limit orders, day, as spreads so both legs\nfill together. Prices from the 1st-edition\nscreenshots; check live quotes before trading.",
         fontsize=5.8, va="top", color=D1, transform=axt.transAxes)
save(fig, "fig6-07_covered_call_roll_schematic", "Schematic replacing the broker screenshots. Roll up (same expiry, higher strike) is not shown.")
