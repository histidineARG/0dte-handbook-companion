"""Fig 5-15 (1st ed. image20): box plot of SPY monthly total returns."""
from common import *
m = monthly_returns("SPY")
box(m, "fig5-15_spy_monthly_return_box", f"SPY monthly returns, {m.index[0]:%Y}–{m.index[-1]:%Y}: spread and outliers",
    "Monthly total return", src("SPY", extra="Box = middle 50%; whiskers 1.5×IQR; circles = outliers."), "fig5-15")
