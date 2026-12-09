"""Render four fictional expiry P/L charts; never connect to TWS."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from handbook_ibkr.strategy_lab import examples

out = Path("output/strategy-lab")
out.mkdir(parents=True, exist_ok=True)
fig, axes = plt.subplots(2, 2, figsize=(10, 7))
for ax, (name, example) in zip(axes.flat, examples().items(), strict=True):
    prices = [x / 2 for x in range(301)]
    ax.plot(prices, [example.pnl(x) for x in prices])
    ax.axhline(0, color="grey", lw=0.8)
    for strike in sorted({x.strike for x in example.legs if x.kind != "STK"}):
        ax.axvline(strike, color="grey", alpha=0.25)
    ax.set(
        title=name.replace("_", " ").title(), xlabel="Terminal underlying price", ylabel="Expiry P/L (USD)"
    )
    ax.grid(alpha=0.15)
fig.suptitle("SYNTHETIC teaching examples — expiry only, zero costs; no broker connection")
fig.tight_layout()
for ext in ("png", "svg"):
    fig.savefig(out / f"four_payoffs.{ext}", dpi=180)
