"""Model-priced 0DTE SPX iron butterflies / iron condors, opened at the open and held to
the 4:00 PM close, 2022-05-16 .. 2026-10-30, and Kelly sizing on the resulting P/L.
PRICING MODEL (approximation, NOT real fills): Black-Scholes, r=q=0, flat vol =
VIX1D opening value (business-day annualization, T = 1/252). Ignores skew, bid/ask beyond
an explicit cost assumption, intraday adjustments and stops. Strikes continuous."""
import json, numpy as np, pandas as pd
from scipy.stats import norm
from pipeline_common import *
p = pd.read_csv(OUT/"spx_vol_panel.csv", index_col=0, parse_dates=True)
p = p.loc["2022-05-16":"2026-10-30"].dropna(subset=["vix1d_open","spx_open","spx"])
S0, ST = p.spx_open.values, p.spx.values
sig = p.vix1d_open.values/100; T = 1/252; sT = sig*np.sqrt(T)
def bs(S,K,s,cp):
    d1 = (np.log(S/K)+0.5*s**2)/s; d2 = d1-s
    return S*norm.cdf(d1)-K*norm.cdf(d2) if cp=="c" else K*norm.cdf(-d2)-S*norm.cdf(-d1)
COST_PER_LEG = 0.10   # index points per leg (slippage+fees proxy), assumption
def structure(k_short, k_long):
    """short put/call at S0*exp(-/+k_short*sT), long wings at k_long*sT. k_short=0 -> iron fly."""
    Kps, Kcs = S0*np.exp(-k_short*sT), S0*np.exp(k_short*sT)
    Kpl, Kcl = S0*np.exp(-k_long*sT), S0*np.exp(k_long*sT)
    credit = (bs(S0,Kps,sT,"p")+bs(S0,Kcs,sT,"c")-bs(S0,Kpl,sT,"p")-bs(S0,Kcl,sT,"c"))
    credit_net = credit - 4*COST_PER_LEG
    payoff = (np.maximum(Kps-ST,0)-np.maximum(Kpl-ST,0)+np.maximum(ST-Kcs,0)-np.maximum(ST-Kcl,0))
    width = np.maximum(Kps-Kpl, Kcl-Kcs)
    pnl = credit_net - payoff
    maxloss = width - credit_net
    R = pnl/maxloss
    be_dn, be_up = Kps-credit_net, Kcs+credit_net
    model_pop = norm.cdf(np.log(be_up/S0)/sT) - norm.cdf(np.log(be_dn/S0)/sT)
    return dict(credit=credit_net, pnl=pnl, R=R, maxloss=maxloss, width=width, model_pop=model_pop,
                credit_over_width=credit_net/width)
def kelly(R):
    fs = np.linspace(0,1,2001); g = np.array([np.mean(np.log1p(f*R)) for f in fs])
    i = g.argmax(); return fs, g, fs[i], g[i]
cases = {"IronFly_wings_1.0sd": (0,1.0), "IronFly_wings_1.5sd": (0,1.5), "IronFly_wings_2.0sd": (0,2.0),
         "IronCondor_short_1.0sd_long_1.5sd": (1.0,1.5), "IronCondor_short_1.28sd_long_1.8sd": (1.28,1.8),
         "IronCondor_short_1.65sd_long_2.2sd": (1.65,2.2)}
out, curves = {}, {}
for name,(ks,kl) in cases.items():
    s = structure(ks,kl); R = s["R"]
    fs,g,fk,gk = kelly(R)
    curves[name] = (fs,g)
    def growth(f): return float(np.mean(np.log1p(f*R)))
    out[name] = {"short_sd": ks, "long_sd": kl, "n_days": int(len(R)),
       "median_credit_pts": float(np.median(s["credit"])), "median_width_pts": float(np.median(s["width"])),
       "median_credit_over_width": float(np.median(s["credit_over_width"])),
       "model_POP_mean": float(np.mean(s["model_pop"])*100),
       "empirical_win_rate": float((s["pnl"]>0).mean()*100),
       "pct_full_max_loss": float((R<=-0.999).mean()*100),
       "mean_R_per_trade_pct_of_maxloss": float(R.mean()*100),
       "median_R": float(np.median(R)*100), "worst_R": float(R.min()*100),
       "worst_date": str(p.index[R.argmin()].date()),
       "mean_pnl_pts": float(s["pnl"].mean()),
       "kelly_fraction_of_bankroll_at_max_risk": float(fk),
       "growth_per_trade_full_kelly_pct": gk*100, "growth_half_kelly_pct": growth(fk/2)*100,
       "growth_quarter_kelly_pct": growth(fk/4)*100}
    by_year = pd.Series(R, index=p.index).groupby(p.index.year).agg(["mean","count", lambda x:(x>0).mean()])
    out[name]["by_year_meanR_pct"] = {int(k): float(v*100) for k,v in by_year["mean"].items()}
    out[name]["by_year_winrate"] = {int(k): float(v*100) for k,v in by_year["<lambda_0>"].items()}
# bootstrap drawdowns for one condor and one fly
rng = np.random.default_rng(20261115)
dd = {}
for name in ["IronFly_wings_1.5sd","IronCondor_short_1.28sd_long_1.8sd"]:
    R = structure(*cases[name])["R"]; fk = out[name]["kelly_fraction_of_bankroll_at_max_risk"]
    dd[name] = {}
    for lab,f in [("full",fk),("half",fk/2),("quarter",fk/4),("fixed_2pct",0.02)]:
        if f<=0: continue
        sims = rng.choice(R,(5000,252)); eq = np.cumprod(1+f*sims,axis=1)
        peak = np.maximum.accumulate(eq,axis=1); mdd = (1-eq/peak).max(axis=1)
        dd[name][lab] = {"f": float(f), "median_1y_return_pct": float((np.median(eq[:,-1])-1)*100),
            "p5_1y_return_pct": float((np.percentile(eq[:,-1],5)-1)*100),
            "median_maxDD_pct": float(np.median(mdd)*100), "p95_maxDD_pct": float(np.percentile(mdd,95)*100),
            "prob_DD_gt_30pct": float((mdd>0.3).mean()*100)}
out["_bootstrap_drawdowns_252_trades"] = dd
out["_assumptions"] = {"pricing": "Black-Scholes flat vol = VIX1D open; T=1/252; r=q=0",
   "cost_per_leg_points": COST_PER_LEG, "entry": "SPX open (Yahoo ^GSPC Open)", "exit": "SPX close (cash-settled PM)",
   "period": [str(p.index[0].date()), str(p.index[-1].date())]}
json.dump(out, open(OUT/"structures_kelly.json","w"), indent=1)
np.save(OUT/"kelly_curves.npy", {k:(v[0],v[1]) for k,v in curves.items()}, allow_pickle=True)
for k,v in out.items():
    if k.startswith("_"): continue
    print(k, {kk: (round(vv,3) if isinstance(vv,float) else vv) for kk,vv in v.items() if not kk.startswith("by_")})
print(json.dumps(dd, indent=1))
