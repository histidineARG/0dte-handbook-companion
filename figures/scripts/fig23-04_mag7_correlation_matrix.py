"""Fig 23-04 (2026 edition, new): pairwise correlation matrix of daily price returns
for the Mag 7, SPY and QQQ, from public daily closes.

One full-period panel (2024-01-01 to the data cutoff, last session 2026-10-30) and a
three-panel figure by calendar year (2026 partial). Pearson correlations of split-adjusted
close-to-close (price) returns; META is the FB→META series. Values annotated to two
decimals. Average pairwise correlation is the mean of the 21 off-diagonal Mag 7 pairs;
average vs SPY is the mean of the seven names' correlations with SPY. No index weights.
The derived correlation table is written to figures/data/public/mag7_correlation_matrices.csv
(correlations only; no prices or raw returns).
"""
from common import *
from matplotlib.colors import LinearSegmentedColormap
from public_equity import (
    DATA_CUTOFF,
    available,
    corr_matrices_long,
    last_session,
    mag7_corr_matrices,
)

CM = LinearSegmentedColormap.from_list("corr_grey", ["#ffffff", "#111111"])
PUBLIC = FIG / "data" / "public"
STEM = "fig23-04_mag7_correlation_matrix"
STEM_YEAR = "fig23-04_mag7_correlation_matrix_by_year"


def _heatmap(ax, mat, title, subtitle=None, fs=6.5, hide_cbar_label=False,
             family=None, show_ylabels=True, tick_fs=6.5):
    im = ax.imshow(mat.values, cmap=CM, vmin=0, vmax=1, interpolation="nearest")
    labs = list(mat.columns)
    ax.set_xticks(range(len(labs)), labs, rotation=45, ha="right", fontsize=tick_fs)
    if show_ylabels:
        ax.set_yticks(range(len(labs)), labs, fontsize=tick_fs)
    else:
        ax.set_yticks(range(len(labs)))
        ax.set_yticklabels([])
    ax.tick_params(length=0, pad=1.5)
    for sp in ax.spines.values():
        sp.set_visible(True)
        sp.set_linewidth(0.4)
        sp.set_color(INK)
    # separate the Mag 7 block from SPY / QQQ
    if mat.shape[0] > 7:
        ax.axhline(6.5, color=INK, lw=0.5)
        ax.axvline(6.5, color=INK, lw=0.5)
    kw = dict(ha="center", va="center", fontsize=fs)
    if family:
        kw["fontfamily"] = family
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = float(mat.values[i, j])
            ax.text(j, i, f"{v:.2f}", color="white" if v >= 0.55 else INK, **kw)
    ax.set_title(title, fontsize=8 if hide_cbar_label else 9, pad=6)
    if subtitle:
        ax.set_xlabel(subtitle, fontsize=6.5, labelpad=4)
    ax.set_aspect("equal")
    ax.set_xlim(-0.5, mat.shape[1] - 0.5)
    ax.set_ylim(mat.shape[0] - 0.5, -0.5)
    return im


def _sub(p, year_star=False):
    last = p["last"]
    star = "*" if year_star else ""
    return (f"Avg pairwise (Mag 7){star}: {p['avg_pairwise']:.2f}   "
            f"Avg vs SPY: {p['avg_vs_spy']:.2f}   {p['n']} sessions")


def main():
    periods = mag7_corr_matrices()
    last = last_session()
    long = corr_matrices_long(periods)
    PUBLIC.mkdir(parents=True, exist_ok=True)
    csv_path = PUBLIC / "mag7_correlation_matrices.csv"
    long.to_csv(csv_path, index=False, float_format="%.8f")

    full = periods["2024_2026"]
    fig, ax = new(FULL, 4.35)
    im = _heatmap(ax, full["matrix"],
                  "Mag 7, SPY and QQQ: correlation of daily returns, 2024–2026",
                  _sub(full) + f", 2 Jan 2024–{last.strftime('%-d %b %Y')}",
                  fs=7)
    cbar = fig.colorbar(im, ax=ax, fraction=0.045, pad=0.03)
    cbar.set_label("Correlation", fontsize=6.5)
    cbar.set_ticks([0, 0.25, 0.5, 0.75, 1.0])
    cbar.ax.tick_params(labelsize=6, length=2, width=0.4)
    record(STEM, data_cutoff=str(DATA_CUTOFF.date()), last_session=str(last.date()),
           n_2024_2026=full["n"],
           avg_pairwise_2024_2026=full["avg_pairwise"], avg_vs_spy_2024_2026=full["avg_vs_spy"],
           avg_vs_qqq_2024_2026=full["avg_vs_qqq"],
           **{f"n_{k}": periods[k]["n"] for k in ("2024", "2025", "2026")},
           **{f"avg_pairwise_{k}": periods[k]["avg_pairwise"] for k in ("2024", "2025", "2026")},
           **{f"avg_vs_spy_{k}": periods[k]["avg_vs_spy"] for k in ("2024", "2025", "2026")})
    save(fig, STEM,
         f"Daily closing prices, split-adjusted (price returns). "
         f"2026 through {last.date()} (partial year). Average pairwise = mean of the 21 Mag 7 pairs. "
         "Equal-weight / single names only; no market-cap history.")

    fig2 = plt.figure(figsize=(FULL, 5.85))
    gs = fig2.add_gridspec(2, 3, width_ratios=[1.05, 1, 0.08],
                           left=0.09, right=0.92, top=0.90, bottom=0.14,
                           wspace=0.18, hspace=0.52)
    axes_map = {"2024": fig2.add_subplot(gs[0, 0]), "2025": fig2.add_subplot(gs[0, 1]),
                "2026": fig2.add_subplot(gs[1, 0])}
    im2 = None
    for key, title in (("2024", "2024"), ("2025", "2025"), ("2026", "2026*")):
        p = periods[key]
        im2 = _heatmap(axes_map[key], p["matrix"], title,
                       f"pair {p['avg_pairwise']:.2f}   vs SPY {p['avg_vs_spy']:.2f}   {p['n']} sessions",
                       fs=5.0, hide_cbar_label=True, family="DejaVu Sans",
                       show_ylabels=(key != "2025"), tick_fs=6.0)
    rec = fig2.add_subplot(gs[1, 1])
    rec.set_axis_off()
    rec.set_xlim(0, 1)
    rec.set_ylim(0, 1)
    rec.set_title("Averages", fontsize=8, pad=6)
    lines = [
        "Pairwise (21 Mag 7 pairs)",
        f"  2024      {periods['2024']['avg_pairwise']:.2f}   ({periods['2024']['n']} sess.)",
        f"  2025      {periods['2025']['avg_pairwise']:.2f}   ({periods['2025']['n']} sess.)",
        f"  2026*     {periods['2026']['avg_pairwise']:.2f}   ({periods['2026']['n']} sess.)",
        "",
        "Vs SPY (mean of seven)",
        f"  2024      {periods['2024']['avg_vs_spy']:.2f}",
        f"  2025      {periods['2025']['avg_vs_spy']:.2f}",
        f"  2026*     {periods['2026']['avg_vs_spy']:.2f}",
        "",
        "Pooled 2024–2026",
        f"  pairwise  {periods['2024_2026']['avg_pairwise']:.2f}",
        f"  vs SPY    {periods['2024_2026']['avg_vs_spy']:.2f}   ({periods['2024_2026']['n']} sess.)",
    ]
    rec.text(0.02, 0.96, "\n".join(lines), va="top", ha="left", fontsize=6.5,
             family="DejaVu Serif", linespacing=1.35, color=INK,
             transform=rec.transAxes)
    cax = fig2.add_subplot(gs[:, 2])
    cbar2 = fig2.colorbar(im2, cax=cax)
    cbar2.set_label("Correlation", fontsize=6.5)
    cbar2.set_ticks([0, 0.25, 0.5, 0.75, 1.0])
    cbar2.ax.tick_params(labelsize=6, length=2, width=0.4)
    fig2.suptitle("Mag 7, SPY and QQQ: correlation of daily returns by year", fontsize=9, y=0.98)
    save(fig2, STEM_YEAR,
         f"Daily closing prices, split-adjusted (price returns). "
         f"*2026 through {last.date()} (partial year). Same grayscale scale (0 to 1) as fig23-04. "
         "Average pairwise = mean of the 21 Mag 7 pairs.",
         tight=False)
    print("wrote", csv_path.name, "rows", len(long))


if available():
    main()
