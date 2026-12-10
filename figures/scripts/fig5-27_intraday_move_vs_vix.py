"""Fig 5-27 (1st ed. image32): |SPY intraday change| vs VIX at the open."""
from common import *
vix_scatter("fig5-27_intraday_move_vs_vix", "fig5-27", "intraday", "vix_open", "SPY intraday change vs VIX",
     "|Open-to-close change|", "VIX at the open")
