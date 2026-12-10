"""Fig 5-14 (1st ed. image19): histogram of SPY monthly total returns."""
from common import *
m = monthly_returns("SPY")
hist(m, "fig5-14_spy_monthly_return_hist", f"SPY monthly returns, {m.index[0]:%b %Y}–{m.index[-1]:%b %Y}",
     "Monthly total return", (-18, 14), 1.0, src("SPY", extra="Month-end adjusted close."), "fig5-14")
