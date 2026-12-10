"""Fig 5-18 (1st ed. image23): box plot of SPY daily total returns."""
from common import *
r = spy_returns()
box(r.daily, "fig5-18_spy_daily_return_box", f"SPY daily returns, 1993–{r.index[-1]:%Y}: tight middle, long tails",
    "Daily close-to-close total return", src("SPY", extra="Box = middle 50%; whiskers 1.5×IQR; circles = outliers."), "fig5-18")
