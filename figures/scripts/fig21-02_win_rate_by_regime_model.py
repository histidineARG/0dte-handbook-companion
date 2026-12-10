"""Fig 21-02 MODEL (book Figure 11-2): win rate and mean P/L of five next-day short-premium structures
by trend x VIX regime. Black-Scholes at the T-1 VIX close, entry at the T-1 close, settled at the T close.
Structures (illustrative): 0.10-delta put and call verticals 10 points wide at SPX 5,000 (scaled), the
iron condor of the two, an iron butterfly with wings at +/-1.5 x the modeled straddle, a 0.16-delta
strangle. Costs: 0.10 index points per leg at SPX 5,000 (scaled). Public data only."""
from common import *
from model_options import MODEL_NOTE, outcome, regime_sample, win_and_mean_plot, STRUCTS

s = regime_sample()
lo, hi = s.attrs["vix_edges"]
groups = [(f"{t} / {v} VIX", s[(s.trend == t) & (s.vix_tercile == v)])
          for t in ("bull", "bear") for v in ("low", "mid", "high")]
mid = regime_sample(cost_at_ref=0.0)
haircut = regime_sample(vol_mult=0.85)
sens = {}
for name, d in (("mid_no_cost", mid), ("vol_x0.85", haircut)):
    sens[name] = {f"{t}_{v}": {k: outcome(d[(d.trend == t) & (d.vix_tercile == v)], k) for k in STRUCTS}
                  for t in ("bull", "bear") for v in ("low", "mid", "high")}
pooled = {k: outcome(s, k) for k in STRUCTS}
win_and_mean_plot(groups, f"Modeled next-day short premium by trend × VIX regime, {s.index[0].year}–{s.index[-1].year}",
                  "fig21-02_win_rate_by_regime_model",
                  f"S&P 500 from Yahoo Finance; VIX from Cboe. {MODEL_NOTE} Entry at the T−1 close at the VIX "
                  "close, settled at the next close; 0.10 pt/leg cost at SPX 5,000.",
                  "fig21-02m", extra_record={"vix_edges": [lo, hi], "pooled": pooled, "sensitivity": sens},
                  height=4.2)
