"""Fig 7-03 (1st ed. images 53+54): SPY iron butterfly 445/450/450/455, credit $2.81."""
from common import *
legs = "SELL −1  450 call\nBUY  +1  455 call\nSELL −1  450 put\nBUY  +1  445 put"
ironfly_plot("fig7-03_iron_butterfly_risk_profile", "fig7-03", "iron butterfly 445/450/455", 450, 450, 455, 445, 2.81, legs)
