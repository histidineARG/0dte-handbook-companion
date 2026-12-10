"""Sensitivity of model edge & Kelly to the ATM-vol assumption (VIX1D is a model-free
variance measure that includes OTM wings; at-the-money implied vol is usually lower) and to costs."""
import json, numpy as np, importlib.util, pathlib
spec = importlib.util.spec_from_file_location("m", pathlib.Path(__file__).with_name("04_structures_kelly.py"))
src = pathlib.Path(spec.origin).read_text().split("cases = {")[0]
ns = {}; exec(src.replace('from pipeline_common import *','import sys; sys.path.insert(0, "%s"); from pipeline_common import *' % pathlib.Path(__file__).parent), ns)
res = {}
base_sig = ns["sig"].copy()
for scale in [1.0, 0.9, 0.85, 0.8]:
    for cost in [0.0, 0.10, 0.25]:
        ns["sT"][:] = base_sig*scale*np.sqrt(ns["T"]); ns["COST_PER_LEG"] = cost
        # rebind globals used inside structure()
        ns["structure"].__globals__["COST_PER_LEG"] = cost
        for name,(ks,kl) in {"IronFly_wings_1.5sd":(0,1.5),"IronCondor_short_1.28sd_long_1.8sd":(1.28,1.8)}.items():
            s = ns["structure"](ks,kl); R = s["R"]
            fs,g,fk,gk = ns["kelly"](R)
            res[f"{name}|volx{scale}|cost{cost}"] = {"win_rate": float((R>0).mean()*100),
               "mean_R_pct": float(R.mean()*100), "kelly_f": float(fk)}
json.dump(res, open(ns["OUT"]/"sensitivity.json","w"), indent=1)
for k,v in res.items(): print(k, {a: round(b,3) for a,b in v.items()})
