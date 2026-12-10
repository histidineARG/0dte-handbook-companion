"""Fig 4-03 (1st ed. image7): short call P/L at expiration. Book example: K=$50, premium $2."""
from common import *
single_option("fig4-03_short_call_payoff", "Short call: premium kept, unlimited risk above the strike", "call", "short", 50, 2,
              "Max profit = premium = $2\nMax loss = unlimited\nAt $55: $2 − ($55 − $50) = −$3")
