"""Fig 4-02 (1st ed. image6): long put P/L at expiration. Book example: K=$50, premium $5."""
from common import *
single_option("fig4-02_long_put_payoff", "Long put: limited loss, large but capped upside", "put", "long", 50, 5,
              "Max loss = premium = $5\nMax profit = $50 − $5 = $45 (price to 0)")
