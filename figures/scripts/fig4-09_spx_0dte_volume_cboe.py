"""Fig 4-09 PUBLIC (replaces the 1st-edition Tue/Thu volume chart, image10): SPX 0DTE options as a share of
all SPX option volume and their average daily volume, as reported by Cboe. Data:
figures/data/public/cboe_spx_0dte_volume.csv (one row per figure Cboe published, with the period it covers
and its source URL). Periods differ (full year, year to date, quarter, month), so the bars are labelled with
their period and are not a continuous series. No model; published Cboe figures only."""
import numpy as np

from common import *

PUBLIC = FIG / "data" / "public"
d = pd.read_csv(PUBLIC / "cboe_spx_0dte_volume.csv", parse_dates=["start", "end"]).sort_values(["end", "start"])
fig, (ax, ax2) = new(FULL, 3.6, nrows=2, sharex=True, gridspec_kw={"height_ratios": [1.6, 1]})
x = np.arange(len(d))
style = {"year": (D1, ""), "year_to_date": ("white", "////"), "quarter": (D3, ""), "month": ("white", "....")}
seen = set()
for i, r in enumerate(d.itertuples()):
    col, h = style[r.kind]
    lab = {"year": "full year", "year_to_date": "year to date", "quarter": "quarter", "month": "month"}[r.kind]
    kw = dict(label=lab) if lab not in seen else {}
    seen.add(lab)
    if not np.isnan(r.spx_0dte_share_pct):
        ax.bar(i, r.spx_0dte_share_pct, 0.7, color=col, hatch=h, edgecolor=INK, lw=0.4, **kw)
        ax.text(i, r.spx_0dte_share_pct + 1.5, f"{r.spx_0dte_share_pct:.0f}%", ha="center", fontsize=6)
    if not np.isnan(r.spx_0dte_adv_millions):
        ax2.bar(i, r.spx_0dte_adv_millions, 0.7, color=col, hatch=h, edgecolor=INK, lw=0.4)
        ax2.text(i, r.spx_0dte_adv_millions + 0.1, f"{r.spx_0dte_adv_millions:.2g}m", ha="center", fontsize=6)
ax.set_ylim(0, 75); ax.set_ylabel("Share of SPX\noption volume (%)")
ax.legend(fontsize=6, loc="upper left", ncol=2)
ax2.set_ylim(0, 3.2); ax2.set_ylabel("Contracts a day\n(millions)")
ax2.set_xticks(x, [p.replace(" ", "\n") for p in d.period], fontsize=6)
ax.set_title("SPX 0DTE options: share of SPX volume and daily volume (Cboe)", fontsize=8.5)
record("fig4-09p", rows=d[["period", "spx_0dte_share_pct", "spx_0dte_adv_millions", "status"]]
       .astype(object).where(d.notna(), None).to_dict(orient="records"))
save(fig, "fig4-09_spx_0dte_volume_cboe",
     "Data: Cboe Global Markets volume reports and Cboe Insights (2024 YTD figure as quoted by Benzinga); "
     "periods differ as labelled. Blank: not reported for that period.")
