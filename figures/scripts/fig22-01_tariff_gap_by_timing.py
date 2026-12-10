"""Fig 22-01 (2026 edition, new): SPX overnight gap and open-to-close move on tariff event days, by when the
news hit, versus all other sessions, 2018-03-01 to the data cutoff (last session 2026-10-30).

Events: figures/data/public/tariff_events.csv (public, one source URL per row; effective_trading_day = first
session that could trade on the news; duplicates on the same session counted once). Prices: public daily
SPX (Yahoo ^GSPC, Stooq fallback) open and close. Means of absolute values.
"""
import numpy as np
from common import *
from public_equity import available, gaps_with_events, last_session

ORDER = [("no event", "No event"), ("pre_open", "Pre-open"), ("weekend", "Weekend"),
         ("after_close", "After close"), ("intraday", "Intraday")]


def main():
    g = gaps_with_events()
    g = g[g.symbol == "SPX"].copy()
    g["grp"] = np.where(g.event, g.timing, "no event")
    t = g.groupby("grp").agg(n=("date", "size"), gap=("overnight_gap_pct", lambda x: x.abs().mean()),
                             oc=("open_to_close_pct", lambda x: x.abs().mean()),
                             cc=("close_to_close_pct", lambda x: x.abs().mean()))
    x = np.arange(len(ORDER))
    fig, ax = new(FULL, 2.6)
    gap = [t.loc[k, "gap"] for k, _ in ORDER]; oc = [t.loc[k, "oc"] for k, _ in ORDER]
    ax.bar(x - 0.2, gap, 0.4, color=D1, edgecolor=INK, lw=0.3, label="|overnight gap| (prior close → open)")
    ax.bar(x + 0.2, oc, 0.4, color=D3, edgecolor=INK, lw=0.3, hatch="///", label="|open → close|")
    for i, (k, _) in enumerate(ORDER):
        ax.text(x[i] - 0.2, gap[i] + 0.03, f"{gap[i]:.2f}", ha="center", fontsize=6)
        ax.text(x[i] + 0.2, oc[i] + 0.03, f"{oc[i]:.2f}", ha="center", fontsize=6)
    ax.set_xticks(x, [f"{lab}\n(n={int(t.loc[k, 'n']):,})" for k, lab in ORDER], fontsize=6.5)
    ax.set_ylabel("Mean absolute move (%)"); ax.legend(fontsize=6, frameon=False)
    ax.set_title("SPX on tariff event days by timing of the news, 2018–2026", fontsize=9)
    rec = {f"{k}_{c}": t.loc[k, c] for k, _ in ORDER for c in ("n", "gap", "oc", "cc")}
    ev = g[g.event]
    for d in ("escalation", "de-escalation"):
        e = ev[ev.direction == d]
        rec[f"{d}_n"] = len(e)
        for c, col in [("gap", "overnight_gap_pct"), ("oc", "open_to_close_pct"), ("cc", "close_to_close_pct")]:
            rec[f"{d}_mean_{c}"] = e[col].mean()
    record("fig22-01", **{k: (int(v) if k.endswith("_n") else v) for k, v in rec.items()})
    save(fig, "fig22-01_tariff_gap_by_timing",
         "Tariff event list (sourced per row; some rows unverified). "
         f"Daily SPX open and close, 2018-03-01 to {last_session().date()}.")


if available():
    main()
