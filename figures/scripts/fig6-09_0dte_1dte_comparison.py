"""Fig 6-9 (2026 edition, new): fixed-rule 0DTE and 1DTE covered-call models versus SPY, price only,
Nov 10, 2022 - Oct 30, 2026. Upper panel: portfolio indices without a haircut. Lower panel: cumulative model returns with
$0.02 deducted per sale under three assumed-volatility multipliers.

The rules, the timing and the accounting are in covered_call_compare.py (all MODELED, no option quotes). Inputs, both public:
SPY open and close (Yahoo Finance via yfinance) and the VIX1D close (Cboe Global Indices), downloaded and cached by common.py.
Both models use the previous session's VIX1D close; the 0DTE entry uses no same-day volatility value.

Output: figures/out/fig6-09_0dte_1dte_comparison.png and .svg, and fig6-09_0dte_1dte_comparison_results.json with every
window / haircut / volatility scenario (the numbers behind Tables 6-1 and 6-2).
(run: python figures/scripts/fig6-09_0dte_1dte_comparison.py)
"""
import datetime
import json

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from common import OUT, cboe, yahoo
from covered_call_compare import RULES, rows_from_frame, run_all

spy = yahoo("SPY")
frame = pd.DataFrame({"open": spy["Open"], "close": spy["Close"],
                      "vix1d_close": cboe("VIX1D")["Close"]}).loc[RULES["initial_close"]:RULES["data_cutoff"]]
if frame.isna().any().any():
    raise ValueError("missing SPY open/close or VIX1D close; the rules forbid filling gaps")
rows = rows_from_frame(frame)
assert rows[0]["date"] == RULES["initial_close"] and rows[-1]["date"] == RULES["data_cutoff"]
result, curves = run_all(rows)

plt.rcdefaults()   # common.py sets the print style of the other figures; this one uses matplotlib defaults
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
fig, (ax, ax2) = plt.subplots(2, 1, figsize=(6.5, 6), gridspec_kw={"height_ratios": [1.5, 1]}, layout="constrained")
for key, style, color, label in [("SPY", "--", ".55", "SPY price only"), ("1DTE_haircut_0.00", "-", ".35", "1DTE model"),
                                 ("0DTE_haircut_0.00", "-", ".05", "0DTE model")]:
    nav = [x["nav"] for x in curves[key]]
    dates = [datetime.date.fromisoformat(x["date"]) for x in curves[key]]
    ax.plot(dates, [x / nav[0] * 100 for x in nav], ls=style, color=color, label=label)
ax.set_title("Same-day vs previous-close call entry — modeled, not fills", loc="left", fontsize=10)
ax.set_ylabel("Portfolio index (initial capital = 100)")
ax.set_xlabel("Date")
ax.legend(frameon=False, fontsize=7, loc="upper left")
for mode, color, style in [("0DTE", ".05", "-"), ("1DTE", ".4", "--")]:
    cases = [x for x in result["sensitivity"] if x["window"] == "extended" and x["mode"] == mode and x["haircut"] == .02]
    ax2.plot([x["vol_multiplier"] for x in cases], [x["cumulative_return_pct"] for x in cases], marker="o", color=color,
             ls=style, label=mode + " model, $0.02 per sale")
ax2.axhline(result["windows"]["extended"]["SPY"]["cumulative_return_pct"], color=".6", ls=":", label="SPY price return")
ax2.set_title("Three assumed-volatility scenarios; fixed rules and dates", loc="left", fontsize=9)
ax2.set_ylabel("Cumulative return (%)")
ax2.set_xlabel("Prior-close VIX1D multiplier (×)")
ax2.set_xticks([.85, 1, 1.15])
ax2.legend(frameon=False, fontsize=7, loc="upper left")
fig.text(.02, -.10, "Nov 10, 2022–Oct 30, 2026. Sources: Yahoo SPY open/close; Cboe prior-close VIX1D.\n"
         "Top: no haircut. Both models: flat-volatility Black–Scholes, r=q=0, T=1/252.\n"
         "One stock share held overnight; no dividends, early exercise or actual option quotes.", fontsize=6)
for ext in ("png", "svg"):
    fig.savefig(OUT / f"fig6-09_0dte_1dte_comparison.{ext}", dpi=260, bbox_inches="tight")
svg = OUT / "fig6-09_0dte_1dte_comparison.svg"
svg.write_text("\n".join(line.rstrip() for line in svg.read_text().splitlines()) + "\n")
plt.close(fig)
(OUT / "fig6-09_0dte_1dte_comparison_results.json").write_text(json.dumps(result, indent=2) + "\n")
for label, v in result["windows"].items():
    print(label, {k: round(z["cumulative_return_pct"], 2) for k, z in v.items()})
print("saved", OUT / "fig6-09_0dte_1dte_comparison.png")
