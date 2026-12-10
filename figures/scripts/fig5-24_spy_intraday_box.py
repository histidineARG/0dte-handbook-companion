"""Fig 5-24 (1st ed. image29): box plot of SPY intraday change."""
from common import *
r = spy_returns()
box(r.intraday, "fig5-24_spy_intraday_box", f"SPY intraday change, 1993–{r.index[-1]:%Y}",
    "Open-to-close change", src("SPY", extra="Box = middle 50%; whiskers 1.5×IQR; circles = outliers."), "fig5-24")
