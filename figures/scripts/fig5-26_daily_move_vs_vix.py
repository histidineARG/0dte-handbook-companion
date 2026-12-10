"""Fig 5-26 (1st ed. image31): |SPY daily change| vs prior-day VIX close."""
from common import *
vix_scatter("fig5-26_daily_move_vs_vix", "fig5-26", "daily", "vix_prev_close", "SPY daily change vs VIX",
     "|Daily close-to-close change|", "VIX at the prior close")
