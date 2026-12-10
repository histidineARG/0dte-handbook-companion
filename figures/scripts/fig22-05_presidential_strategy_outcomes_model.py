"""Fig 22-05 MODEL (book Figure 12-2): modeled next-day short premium on presidential-statement sessions
(off-hours vs intraday statements) vs all other sessions, January 2018 to the cutoff.
Event sessions: figures/data/public/presidential_events.csv (public list; one row per reaction session,
non-presidential rows excluded from both groups). Structures and pricing as Fig 21-02 MODEL
(Black-Scholes at the T-1 VIX close, entry at the T-1 close, settled at the T close). Every event session
has a modeled value, so there is no coverage gap. Public data only."""
from common import *
from model_options import MODEL_NOTE, STRUCTS, next_day, outcome, win_and_mean_plot
from public_equity import DATA_CUTOFF, PRES_START, pres_excluded_dates, pres_sessions

nd = next_day().loc[PRES_START:DATA_CUTOFF]
ses = pres_sessions()
ev = set(ses.date)
other = nd[~nd.index.isin(ev | pres_excluded_dates())]
off = nd[nd.index.isin(set(ses[ses.timing_group == "off_hours"].date))]
intr = nd[nd.index.isin(set(ses[ses.timing_group == "intraday"].date))]
allev = nd[nd.index.isin(ev)]
ver = nd[nd.index.isin(set(pres_sessions(verified_only=True).date))]
extra = {"all_events": {k: outcome(allev, k) for k in STRUCTS},
         "verified_events": {k: outcome(ver, k) for k in STRUCTS},
         "n_event_sessions": len(ses), "n_event_with_value": len(allev)}
for per, (a, b) in {"2018-2020": ("2018", "2020"), "2025-2026": ("2025", "2026")}.items():
    e, o = allev.loc[a:b], other.loc[a:b]
    extra[f"period_{per}"] = {"events": {k: outcome(e, k) for k in ("strangle", "iron_fly")},
                              "other": {k: outcome(o, k) for k in ("strangle", "iron_fly")}}
win_and_mean_plot([("other sessions", other), ("off-hours statement", off), ("intraday statement", intr)],
                  f"Modeled next-day short premium on presidential-statement sessions, 2018–{nd.index[-1].year}",
                  "fig22-05_presidential_strategy_outcomes_model",
                  f"S&P 500 from Yahoo Finance; VIX from Cboe; public statement list. {MODEL_NOTE} "
                  "Entry at the T−1 close at the VIX close, settled at the next close; 0.10 pt/leg at SPX 5,000.",
                  "fig22-05m", extra_record=extra)
