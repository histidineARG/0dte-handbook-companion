"""Fig 6-06 (1st ed. image47, a third-party-style diagram): covered call P/L at expiration.
Book example (Ch. 6 'Why Sell Covered Calls'): stock bought at $50, call sold for $5.
The strike is not given in the text; $55 is an [EXAMPLE] value."""
import numpy as np
from common import *
S0, K, C = 50, 55, 5
S = np.linspace(30, 75, 451)
stock = S - S0
short_call = C - np.maximum(S - K, 0)
cc = stock + short_call
fig, ax = new(FULL, 3.2)
ax.axhline(0, color=D1, lw=0.5)
ax.plot(S, stock, color=D2, ls="--", lw=1.0, label="Stock only (bought at $50)")
ax.plot(S, short_call, color=D1, ls=":", lw=1.0, label="Short $55 call (premium $5)")
ax.plot(S, cc, color=INK, lw=1.6, label="Covered call = stock + short call")
ax.axvline(K, color=D3, lw=0.6)
ax.annotate("max profit $10 = ($55 − $50) + $5", (K, 10), xytext=(K + 1.5, 15), fontsize=6.3, arrowprops=dict(arrowstyle="-", lw=0.4))
ax.annotate("break-even $45 = $50 − $5", (45, 0), xytext=(31, 14), fontsize=6.3, arrowprops=dict(arrowstyle="-", lw=0.4))
ax.annotate("at $40: −$5 instead of −$10", (40, -5), xytext=(41, -17), fontsize=6.3, arrowprops=dict(arrowstyle="-", lw=0.4))
ax.set_xlabel("Stock price at expiration ($)"); ax.set_ylabel("Profit / loss per share ($)")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=6.3, borderaxespad=0.2); ax.set_ylim(-22, 26)
ax.set_title("Covered call: premium cushions the downside, caps the upside", pad=24)
save(fig, "fig6-06_covered_call_payoff", "Example from the text: stock $50, call premium $5; the $55 strike is an illustrative value.")
