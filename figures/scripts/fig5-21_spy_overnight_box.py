"""Fig 5-21 (1st ed. image26): box plot of SPY overnight change."""
from common import *
r = spy_returns()
box(r.overnight, "fig5-21_spy_overnight_box", f"SPY overnight change, 1993–{r.index[-1]:%Y}: more big gaps down than up",
    "Overnight change (prior close to open)", src("SPY", extra="Box = middle 50%; whiskers 1.5×IQR; circles = outliers."), "fig5-21")
