"""Fig 22-04 (2026 edition, new): SPX move size on presidential-statement sessions versus all other sessions,
by when the statement came: outside the session (measured by the opening gap) or during it (measured by
open-to-close and by the high-low range over the open), 2018-01-01 to the data cutoff (last session 2026-10-30).

Events: figures/data/public/presidential_events.csv (public, one source URL per row; non_presidential rows such as
retaliation or court rulings excluded, also from the baseline; one row per reaction session). Prices: public
daily SPX (Yahoo ^GSPC, Stooq fallback) open, high, low and close. No intraday bars: the move from
the statement time to the close cannot be measured. Means of absolute values.
"""
import numpy as np
from common import *
from public_equity import available, last_session, pres_moves, pres_sessions

PANELS = [("off_hours_events", "abs_gap", "Off-hours statement\n|prior close → open|"),
          ("intraday_events", "abs_oc", "Intraday statement\n|open → close|"),
          ("intraday_events", "hl_open_pct", "Intraday statement\n(high − low) / open")]


def main():
    s = pres_sessions()
    m = pres_moves(s, symbols=("SPX",))
    t = m.set_index(["period", "group", "metric"])
    x = np.arange(len(PANELS))
    fig, ax = new(FULL, 2.7)
    ev = [t.loc[("all", g, k)] for g, k, _ in PANELS]
    ne = [t.loc[("all", "non_event", k)] for _, k, _ in PANELS]
    ax.bar(x - 0.2, [e["mean"] for e in ev], 0.4, color=D1, edgecolor=INK, lw=0.3, label="Statement sessions")
    ax.bar(x + 0.2, [e["mean"] for e in ne], 0.4, color=D3, edgecolor=INK, lw=0.3, hatch="///", label="All other sessions")
    for i in range(len(PANELS)):
        ax.text(x[i] - 0.2, ev[i]["mean"] + 0.04, f"{ev[i]['mean']:.2f}%\n>2%: {ev[i]['gt2']:.0f}%", ha="center", fontsize=5.8)
        ax.text(x[i] + 0.2, ne[i]["mean"] + 0.04, f"{ne[i]['mean']:.2f}%\n>2%: {ne[i]['gt2']:.0f}%", ha="center", fontsize=5.8)
    ax.set_xticks(x, [f"{lab}\n(n = {int(e['n'])} vs {int(n['n']):,})" for (_, _, lab), e, n in zip(PANELS, ev, ne)],
                  fontsize=6.3)
    ax.set_ylim(0, max(e["mean"] for e in ev) * 1.35)
    ax.set_ylabel("Mean absolute move (%)"); ax.legend(fontsize=6, frameon=False, loc="upper left")
    ax.set_title("SPX on presidential-statement sessions, 2018–2026", fontsize=9)
    rec = {"n_sessions": len(s), "n_off_hours": int(s.any_off.sum()), "n_intraday": int(s.any_intraday.sum()),
           "n_mixed": int((s.timing_group == "mixed").sum()), "last_session": str(last_session().date())}
    for _, r in m.iterrows():
        if r["n"]:
            key = f"{r.period}_{r.group}_{r.metric}"
            rec[f"{key}_n"] = int(r["n"])
            for c in ("mean", "median", "p90", "gt1", "gt2"):
                rec[f"{key}_{c}"] = r[c]
    record("fig22-04", **rec)
    save(fig, "fig22-04_presidential_gap_by_timing",
         "Presidential statement list (sourced per row; 15 rows unverified). "
         f"Daily SPX open and close, 2018-01-01 to {last_session().date()}.")


if available():
    main()
