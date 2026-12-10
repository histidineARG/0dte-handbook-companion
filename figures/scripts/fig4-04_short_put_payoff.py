"""Fig 4-04 (1st ed. image8): short put P/L at expiration. Book example: K=$50, premium $2."""
from common import *
single_option("fig4-04_short_put_payoff", "Short put: premium kept, large risk below the strike", "put", "short", 50, 2,
              "Max profit = premium = $2\nMax loss = $50 − $2 = $48\nAt $45: $2 − ($50 − $45) = −$3")
