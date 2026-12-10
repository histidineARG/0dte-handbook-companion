"""Fig 7-04 (1st ed. images 55+56): SPY iron condor 443/447/453/457, credit $1.01."""
from common import *
legs = "SELL −1  453 call\nBUY  +1  457 call\nSELL −1  447 put\nBUY  +1  443 put"
ironfly_plot("fig7-04_iron_condor_risk_profile", "fig7-04", "iron condor 443/447/453/457", 453, 447, 457, 443, 1.01, legs)
