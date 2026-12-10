"""Fig 22-02 MODEL (book Figure 12-5): modeled next-day short premium on tariff-event sessions vs all other
sessions, and on escalation vs de-escalation sessions, March 2018 to the cutoff.
Events: figures/data/public/tariff_events.csv (first session that could trade each event, one row per
session). Structures and pricing as Fig 21-02 MODEL. Public data only."""
from common import *
from model_options import MODEL_NOTE, STRUCTS, next_day, outcome, win_and_mean_plot
from public_equity import DATA_CUTOFF, tariff_events

nd = next_day().loc["2018-03-01":DATA_CUTOFF]
ev = tariff_events()
ev = ev[ev.effective_trading_day <= DATA_CUTOFF].drop_duplicates("effective_trading_day").set_index("effective_trading_day")
evt = nd[nd.index.isin(ev.index)]
other = nd[~nd.index.isin(ev.index)]
esc = evt[evt.index.isin(ev[ev.direction == "escalation"].index)]
de = evt[evt.index.isin(ev[ev.direction == "de-escalation"].index)]
timing = {t: {k: outcome(evt[evt.index.isin(ev[ev.timing == t].index)], k) for k in ("strangle", "iron_fly")}
          for t in sorted(ev.timing.dropna().unique())}
win_and_mean_plot([("no event", other), ("tariff event", evt), ("escalation", esc), ("de-escalation", de)],
                  f"Modeled next-day short premium on tariff-event sessions, 2018–{nd.index[-1].year}",
                  "fig22-02_tariff_structure_pnl_model",
                  f"S&P 500 from Yahoo Finance; VIX from Cboe; public tariff-event list. {MODEL_NOTE} "
                  "Entry at the T−1 close at the VIX close, settled at the next close; 0.10 pt/leg at SPX 5,000.",
                  "fig22-02m", extra_record={"by_timing": timing, "directions": ev.direction.value_counts().to_dict()})
