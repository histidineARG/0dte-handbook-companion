"""Fig 4-01 (1st ed. image5): long call P/L at expiration. Book example: K=$50, premium $5."""
from common import *
single_option("fig4-01_long_call_payoff", "Long call: limited loss, unlimited upside", "call", "long", 50, 5,
              "Max loss = premium = $5\nMax profit = unlimited")
