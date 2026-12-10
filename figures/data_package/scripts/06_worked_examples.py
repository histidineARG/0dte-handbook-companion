"""Numbers used in the Chapter 7 worked examples (beta-weighted delta, Greeks targets, Kelly)."""
import json, numpy as np, pandas as pd
from scipy.stats import norm
from pipeline_common import *
spy, qqq, spx = yf("SPY"), yf("QQQ"), yf("GSPC")
D0 = "2026-10-30"
P = {"SPY": float(spy.Close[D0]), "QQQ": float(qqq.Close[D0]), "SPX": float(spx.Close[D0])}
P["XSP"] = P["SPX"]/10
r = pd.DataFrame({"spy": spy["Adj Close"].pct_change(), "qqq": qqq["Adj Close"].pct_change()}).dropna().loc["2024-10-31":D0]
beta_qqq = float(np.cov(r.qqq, r.spy)[0,1]/r.spy.var())
betas = {"SPX":1.0, "XSP":1.0, "QQQ": round(beta_qqq,2), "SPY":1.0}
# portfolio: (name, underlying, raw delta in underlying units = option delta x multiplier x qty)
book = [("Short 1 SPX 0DTE iron condor, position delta -0.06", "SPX", -0.06*100*1),
        ("Short 5 XSP 0DTE iron flies, delta +0.10 each", "XSP", +0.10*100*5),
        ("Long 100 QQQ shares", "QQQ", 100.0),
        ("Short 2 QQQ 0DTE calls, delta 0.30 each", "QQQ", -0.30*100*2)]
rows=[]
for name,u,d in book:
    bw = d*betas[u]*P[u]/P["SPY"]
    rows.append({"position":name,"underlying":u,"raw_delta":d,"beta":betas[u],"price":round(P[u],2),
                 "spy_equiv_delta":round(bw,1),"book_ed1_method_delta_x_beta":round(d*betas[u],1)})
tot = sum(x["spy_equiv_delta"] for x in rows)
acct = 250_000
bwd = {"prices_2026_10_30":P, "beta_qqq_vs_spy_2y_daily":beta_qqq, "rows":rows, "total_spy_delta":round(tot,1),
       "dollar_delta":round(tot*P["SPY"]), "pnl_per_1pct_spy":round(tot*P["SPY"]*0.01),
       "pnl_per_1pct_pct_of_account":round(tot*P["SPY"]*0.01/acct*100,3), "account":acct,
       "ed1_target_200_deltas_per_100k": {"pnl_per_$1_spy": 200, "pct_acct_per_$1": 0.2,
            "pnl_per_1pct_spy": round(200*P["SPY"]*0.01), "pct_acct_per_1pct": round(200*P["SPY"]*0.01/100000*100,2),
            "same_at_2023_spy_450": round(200*450*0.01/100000*100,2)}}
# Greeks of an SPX 0DTE iron fly at the open
S=P["SPX"]; vix1d=12.0; s1=vix1d/100/np.sqrt(252); sd_pts=S*s1
def bs(S,K,s,cp):
    d1=(np.log(S/K)+0.5*s*s)/s; d2=d1-s
    return S*norm.cdf(d1)-K*norm.cdf(d2) if cp=="c" else K*norm.cdf(-d2)-S*norm.cdf(-d1)
K=round(S/5)*5; w=85
def fly(Sx, s):
    return (bs(Sx,K,s,"c")+bs(Sx,K,s,"p")-bs(Sx,K+w,s,"c")-bs(Sx,K-w,s,"p"))
cr=fly(S,s1); h=1.0
delta=-(fly(S+h,s1)-fly(S-h,s1))/(2*h); gamma=-(fly(S+h,s1)-2*fly(S,s1)+fly(S-h,s1))/h**2
def pnl_move(m): return (cr - fly(S*(1+m), s1*np.sqrt(0.0001)))  # at expiry approx
mv1=S*0.01
ex = {"SPX":round(S,2),"VIX1D":vix1d,"one_sigma_session_pct":round(s1*100,3),"one_sigma_pts":round(sd_pts,1),
      "body":K,"wings":[K-w,K+w],"credit_pts":round(cr,2),"credit_$":round(cr*100),"max_loss_$":round((w-cr)*100),
      "breakevens":[round(K-cr,1),round(K+cr,1)],"breakeven_in_sigma":round(cr/sd_pts,2),
      "delta_per_contract_x100":round(delta*100,2),"gamma_per_contract_x100":round(gamma*100,4),
      "theta_session_$":round(cr*100),  # all time value decays by 4pm if pinned
      "gamma_loss_1sigma_$_instant":round(0.5*gamma*100*sd_pts**2),
      "gamma_loss_1pct_$_instant":round(0.5*gamma*100*mv1**2),
      "expiry_pnl_if_up_1sigma_$":round((cr-min(sd_pts,w))*100),
      "expiry_pnl_if_up_1pct_$":round((cr-min(mv1,w))*100)}
sk = json.load(open(OUT/"structures_kelly.json"))
json.dump({"beta_weighted_delta":bwd,"iron_fly_greeks":ex}, open(OUT/"worked_examples.json","w"), indent=1)
print(json.dumps({"beta_weighted_delta":bwd,"iron_fly_greeks":ex}, indent=1))
for k in ["IronFly_wings_1.0sd","IronFly_wings_1.5sd","IronCondor_short_1.28sd_long_1.8sd"]:
    print(k, {y: round(v,1) for y,v in sk[k]["by_year_winrate"].items()}, {y: round(v,1) for y,v in sk[k]["by_year_meanR_pct"].items()})
