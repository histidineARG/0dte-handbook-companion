"""Fig 5-23 (1st ed. image28): histogram of SPY intraday (open -> close) change."""
from common import *
r = spy_returns()
hist(r.intraday, "fig5-23_spy_intraday_hist", f"SPY intraday change (open to close), 1993–{r.index[-1]:%Y}",
     "Open-to-close change", (-5, 5), 0.1, src("SPY"), "fig5-23")
