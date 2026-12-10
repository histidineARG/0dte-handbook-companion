"""Fig 23-03 (2026 edition, new): Mag 7 betas and co-movement, 2018-2026, from public daily closes.

Top: trailing 252-session OLS beta of each Mag 7 name on SPY, sampled at month-end (Yahoo/Stooq
split-adjusted closes; META continues the FB series). Bottom: average pairwise
correlation of daily price returns among the seven names by calendar year (21 pairs; 2026 through the data
cutoff, 2026-10-30, partial). Price returns (not dividend-adjusted). No index weights are used, so no
cap-weighted basket is drawn.
"""
import pandas as pd
from common import *
from public_equity import (
    DATA_CUTOFF,
    available,
    last_session,
    mag7_beta,
    pairwise_corr,
    rolling_beta_monthend,
)

NAMES = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA"]


def main():
    rb = rolling_beta_monthend()
    _, pc = pairwise_corr()
    mb = mag7_beta()
    fig, (a1, a2) = new(FULL, 3.8, nrows=2, gridspec_kw={"height_ratios": [1.5, 1]})
    sym = rb.symbol
    styles = dict(zip(NAMES, [(D1, "-"), (D2, "-"), (INK, "-"), (D1, "--"), (D2, "--"), (D1, ":"), (INK, ":")]))
    for n in NAMES:
        d = rb[sym == n].sort_values("date")
        if len(d):
            c, ls = styles[n]
            a1.plot(d.date, d.beta_252, color=c, ls=ls, lw=0.8, label=n)
    a1.axhline(1, color=INK, lw=0.4)
    a1.axvspan(pd.Timestamp("2022-01-01"), pd.Timestamp("2022-12-31"), color=D3, alpha=0.5, lw=0)
    a1.set_ylim(0.4, 3.6)
    a1.set_ylabel("Trailing 252-day\nbeta on SPY"); a1.legend(fontsize=5.5, ncol=4, loc="upper left", frameon=False)
    pa = pc[pc.symbol == "AVG_PAIR"].sort_values("year")
    a2.bar(pa.year.astype(str), pa.avg_corr_with_other_six, color=D2, edgecolor=INK, lw=0.3)
    for i, v in enumerate(pa.avg_corr_with_other_six):
        a2.text(i, v + 0.02, f"{v:.2f}", ha="center", fontsize=6)
    a2.set_ylim(0, 0.85); a2.set_ylabel("Avg pairwise corr")
    lab = list(pa.year.astype(str)); lab[-1] += "*"; a2.set_xticks(range(len(lab)), lab, fontsize=6.5)
    a1.set_title("Mag 7: trailing beta on SPY and pairwise correlation, 2018–2026", fontsize=9)
    ew = mb[(mb.symbol == "EW_MAG7") & (mb.benchmark == "SPY")].set_index("window")
    record("fig23-03", data_cutoff=str(DATA_CUTOFF.date()), last_session=str(last_session().date()),
           ew_n_2024_2026=int(ew.loc["2024_2026", "n"]), ew_r2_2022=ew.loc["2022", "corr"] ** 2, ew_r2_2024_2026=ew.loc["2024_2026", "corr"] ** 2,
           ew_beta_2022=ew.loc["2022", "beta"], ew_beta_2024_2026=ew.loc["2024_2026", "beta"],
           **{f"avg_pair_{int(y)}": v for y, v in zip(pa.year, pa.avg_corr_with_other_six)})
    save(fig, "fig23-03_mag7_beta_correlation",
         f"Daily closing prices, split-adjusted (price returns). Shaded: 2022. *2026 through {last_session().date()} "
         "(partial year). Equal-weight comparisons only; no market-cap history.")


if available():
    main()
