"""Core argument rebuilt: implied variance vs subsequently realized variance.
(1) 30-day: VIX^2 at close t vs annualized realized variance of SPX log returns t+1..t+21.
(2) 1-day: VIX/sqrt(252) and VIX1D at close t-1 vs SPX close(t-1)->close(t);
    VIX1D at open t vs SPX open(t)->close(t)  (0DTE-relevant session).
All vols in annualized % points; variances in (vol pts)^2."""
import json, numpy as np, pandas as pd
from pipeline_common import *
spx = yf("GSPC"); vix = cboe("VIX"); v1d = cboe("VIX1D"); v9d = cboe("VIX9D")
lr = np.log(spx["Close"]).diff()
df = pd.DataFrame({"spx": spx.Close, "spx_open": spx.Open, "lr": lr})
df["vix"] = vix.Close.reindex(df.index)
df["vix_open"] = vix.Open.reindex(df.index)
df["vix1d"] = v1d.Close.reindex(df.index); df["vix1d_open"] = v1d.Open.reindex(df.index)
df["vix9d"] = v9d.Close.reindex(df.index)
H = 21
fwd_sq = sum(df.lr.shift(-k)**2 for k in range(1, H+1))
df["rv21_fwd"] = np.sqrt(fwd_sq*252/H)*100          # annualized %, forward 21 trading days
df["iv2"] = df.vix**2; df["rv2"] = df.rv21_fwd**2
df["vrp_var"] = df.iv2 - df.rv2                      # variance risk premium (vol pts^2)
df["vrp_vol"] = df.vix - df.rv21_fwd                 # in vol points
d30 = df.dropna(subset=["vix","rv21_fwd"]).loc["1990-01-02":"2026-09-30"]
res = {}
def summ(x):
    return {"start": str(x.index[0].date()), "end": str(x.index[-1].date()), "n": int(len(x)),
      "mean_vix": x.vix.mean(), "mean_rv": x.rv21_fwd.mean(),
      "mean_implied_var": x.iv2.mean(), "mean_realized_var": x.rv2.mean(),
      "ratio_realized_to_implied_var": x.rv2.mean()/x.iv2.mean(),
      "pct_days_implied_var_gt_realized": (x.vrp_var>0).mean()*100,
      "median_vrp_vol": x.vrp_vol.median(), "mean_vrp_vol": x.vrp_vol.mean(),
      "p5_vrp_vol": x.vrp_vol.quantile(.05), "min_vrp_vol": x.vrp_vol.min(),
      "min_vrp_date": str(x.vrp_vol.idxmin().date())}
res["30d_1990_2026"] = summ(d30)
res["30d_1993_2023"] = summ(d30.loc["1993-01-29":"2023-01-27"])
res["30d_2023_2026"] = summ(d30.loc["2023-01-30":])
y = d30.groupby(d30.index.year).apply(lambda x: pd.Series({
    "mean_vix": x.vix.mean(), "mean_fwd_rv21": x.rv21_fwd.mean(),
    "vrp_vol_mean": x.vrp_vol.mean(),
    "pct_implied_gt_realized": (x.vrp_var>0).mean()*100,
    "realized_over_implied_var": x.rv2.mean()/x.iv2.mean()}))
y.round(2).to_csv(OUT/"vrp30_yearly.csv")
# worst windows for a variance seller
worst = d30.nsmallest(400, "vrp_vol")
ep = worst.groupby(worst.index.to_period("M")).vrp_vol.min().sort_values().head(10)
res["worst_months_vrp_vol"] = {str(k): float(v) for k,v in ep.items()}

# ---- 1-day horizon ----
df["r_cc"] = df.lr*100                                         # % close-to-close
df["r_oc"] = np.log(df.spx/df.spx_open)*100                     # % open-to-close
df["sig_vix_prev"] = df.vix.shift(1)/np.sqrt(252)
df["sig_v1d_prev"] = df.vix1d.shift(1)/np.sqrt(252)
df["sig_v1d_open"] = df.vix1d_open/np.sqrt(252)
# SPX open data in Yahoo is unreliable before ~2000? check not needed for VIX1D era.
one = {}
def one_day(x, sig, ret, label):
    x = x.dropna(subset=[sig, ret])
    iv = (x[sig]**2); rv = x[ret]**2
    z = x[ret]/x[sig]
    one[label] = {"start": str(x.index[0].date()), "end": str(x.index[-1].date()), "n": int(len(x)),
      "mean_implied_sigma_pct": x[sig].mean(), "rms_implied_sigma_pct": np.sqrt(iv.mean()),
      "realized_rms_move_pct": np.sqrt(rv.mean()), "mean_abs_move_pct": x[ret].abs().mean(),
      "ratio_realized_to_implied_var": rv.mean()/iv.mean(),
      "median_ratio_realized_to_implied_var": float((rv/iv).median()),
      "pct_days_abs_move_lt_1sigma": (z.abs()<1).mean()*100,
      "pct_days_abs_move_gt_2sigma": (z.abs()>2).mean()*100,
      "pct_days_abs_move_gt_3sigma": (z.abs()>3).mean()*100,
      "std_of_z": z.std(),
      # short ATM straddle proxy: premium = sqrt(2/pi)*sigma, payoff=|r|  (% of index)
      "straddle_proxy_mean_pnl_pct_of_index": (np.sqrt(2/np.pi)*x[sig] - x[ret].abs()).mean(),
      "straddle_proxy_win_rate": ((np.sqrt(2/np.pi)*x[sig] - x[ret].abs())>0).mean()*100,
      "straddle_proxy_worst_pct": (np.sqrt(2/np.pi)*x[sig] - x[ret].abs()).min(),
      "straddle_proxy_worst_date": str((np.sqrt(2/np.pi)*x[sig] - x[ret].abs()).idxmin().date())}
    return x.assign(z=z)
one_day(df.loc["1990-01-03":"2026-10-30"], "sig_vix_prev", "r_cc", "VIX_prevclose_vs_SPX_cc_1990_2026")
one_day(df.loc["2022-05-16":"2026-10-30"], "sig_vix_prev", "r_cc", "VIX_prevclose_vs_SPX_cc_2022_2026")
one_day(df.loc["2022-05-16":"2026-10-30"], "sig_v1d_prev", "r_cc", "VIX1D_prevclose_vs_SPX_cc_2022_2026")
z_open = one_day(df.loc["2022-05-16":"2026-10-30"], "sig_v1d_open", "r_oc", "VIX1D_open_vs_SPX_oc_2022_2026")
one_day(df.loc["2023-04-24":"2026-10-30"], "sig_v1d_open", "r_oc", "VIX1D_open_vs_SPX_oc_live_2023_2026")
one_day(df.loc["2023-04-24":"2026-10-30"], "sig_v1d_prev", "r_cc", "VIX1D_prevclose_vs_SPX_cc_live_2023_2026")
res["one_day"] = one
# yearly 1-day (VIX1D open vs open-close)
x = df.loc["2022-05-16":"2026-10-30"].dropna(subset=["sig_v1d_open","r_oc"])
y1 = x.groupby(x.index.year).apply(lambda g: pd.Series({
   "days": len(g), "mean_vix1d_open": g.vix1d_open.mean(),
   "realized_oc_vol_ann": np.sqrt((g.r_oc**2).mean()*252),
   "realized_over_implied_var": (g.r_oc**2).mean()/(g.sig_v1d_open**2).mean(),
   "pct_abs_lt_1sigma": ((g.r_oc/g.sig_v1d_open).abs()<1).mean()*100}))
y1.round(3).to_csv(OUT/"vrp1d_yearly.csv")
# event days
ev = ["2024-08-05","2025-04-03","2025-04-04","2025-04-07","2025-04-08","2025-04-09","2025-04-10","2026-03-30","2026-11-05"]
cols = ["spx","r_cc","r_oc","vix","vix_open","vix1d","vix1d_open","sig_v1d_open"]
evt = df.reindex(pd.to_datetime([e for e in ev if e<= "2026-10-31"]))[cols]
evt["z_oc_vs_vix1d_open"] = evt.r_oc/evt.sig_v1d_open
evt.round(3).to_csv(OUT/"event_days.csv")
res["event_days"] = json.loads(evt.round(3).to_json(orient="index", date_format="iso"))
# monthly series for charts
m = df.loc["2022-05-16":"2026-10-30"].dropna(subset=["sig_v1d_open","r_oc"])
mm = m.groupby(m.index.to_period("M")).apply(lambda g: pd.Series({
   "implied_vix1d_open": np.sqrt((g.vix1d_open**2).mean()),
   "realized_oc": np.sqrt((g.r_oc**2).mean()*252)}))
mm.to_csv(OUT/"vix1d_monthly.csv")
df.to_csv(OUT/"spx_vol_panel.csv")
json.dump(res, open(OUT/"vrp_stats.json","w"), indent=1, default=float)
print(json.dumps({k:v for k,v in res.items() if k!="event_days"}, indent=1, default=lambda o: round(float(o),3)))
print(evt.round(2))
print(y.round(2).tail(6)); print(y1.round(2))
