"""Fig 5-20 (1st ed. image25): histogram of SPY overnight change (prior close -> open)."""
from common import *
r = spy_returns()
hist(r.overnight, "fig5-20_spy_overnight_hist", f"SPY overnight change (prior close to open), 1993–{r.index[-1]:%Y}",
     "Overnight change", (-4, 4), 0.1, src("SPY", extra="Total-return basis (dividends included on ex-dates)."), "fig5-20")
