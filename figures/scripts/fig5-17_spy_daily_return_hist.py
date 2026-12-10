"""Fig 5-17 (1st ed. image22): histogram of SPY daily (close-to-close) total returns."""
from common import *
r = spy_returns()
hist(r.daily, "fig5-17_spy_daily_return_hist", f"SPY daily returns, 1993–{r.index[-1]:%Y}",
     "Daily close-to-close total return", (-5, 5), 0.1, src("SPY", extra="Adjusted close."), "fig5-17")
