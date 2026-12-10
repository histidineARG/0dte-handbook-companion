"""Chapter 5 re-run: SPY daily / overnight / intraday / swing statistics and the
book's original 'VIX-expected-move' day count, for (a) the 1st edition window
1993-01-29..2023-01-27 and (b) the full window through 2026-10-30."""
import json, numpy as np, pandas as pd
from scipy import stats
from pipeline_common import *
r = spy_returns()
vix = cboe("VIX")
r["vix_prev_close"] = vix["Close"].shift(1).reindex(r.index)
r["vix_open"] = vix["Open"].reindex(r.index)
# VIX open before 1992-ish equals close in Cboe file; flag
r["em_daily"] = r.vix_prev_close/np.sqrt(252)   # book formula, % of price
r["em_intra"] = r.vix_open/np.sqrt(252)
res = {}
windows = {"ed1_1993_2023": ("1993-01-29","2023-01-27"),
           "full_1993_2026": ("1993-01-29","2026-10-30"),
           "new_2023_2026": ("2023-01-30","2026-10-30")}
pcts = [0.1,1,10,25,50,75,90,99,99.9]
for k,(a,b) in windows.items():
    w = r.loc[a:b].dropna(subset=["daily"])
    o = {"start": str(w.index[0].date()), "end": str(w.index[-1].date()), "n_days": int(len(w))}
    for col in ["daily","overnight","intraday","swing"]:
        x = w[col]
        o[col] = {"mean": x.mean(), "median": x.median(), "std": x.std(),
                  "skew": stats.skew(x), "excess_kurtosis": stats.kurtosis(x),
                  "pct_pos": (x>0).mean()*100, "pct_neg": (x<0).mean()*100,
                  "n_pos": int((x>0).sum()), "n_neg": int((x<0).sum()), "n_flat": int((x==0).sum()),
                  "pct_within_1": (x.abs()<=1).mean()*100,
                  "percentiles": {str(p): float(np.percentile(x,p)) for p in pcts}}
    # book-style expected-move counts
    v = w.dropna(subset=["em_daily","em_intra"])
    o["book_count"] = {
        "daily_lt_em": float((v.daily.abs()<v.em_daily).mean()*100),
        "intraday_lt_em": float((v.intraday.abs()<v.em_intra).mean()*100),
        "swing_lt_em": float((v.swing<v.em_intra).mean()*100),
        "n": int(len(v))}
    # what a normal (and fat-tailed t) distribution with the SAME realized variance would give
    z = (w.daily - w.daily.mean())/w.daily.std()
    o["pct_abs_lt_1sd_realized"] = float((z.abs()<1).mean()*100)
    o["realized_vol_ann"] = float(w.daily.std()*np.sqrt(252))
    o["mean_vix"] = float(v.vix_prev_close.mean())
    res[k] = o
# yearly table
yr = r.dropna(subset=["em_daily"]).copy(); yr["year"] = yr.index.year
g = yr.groupby("year")
yearly = pd.DataFrame({
  "days": g.size(),
  "spy_price_return_pct": g.apply(lambda x: (x.close.iloc[-1]/ (x.open.iloc[0]))*100-100),
  "realized_vol_pct": g.daily.std()*np.sqrt(252),
  "mean_vix": g.vix_prev_close.mean(),
  "median_abs_intraday_pct": g.intraday.apply(lambda x: x.abs().median()),
  "median_swing_pct": g.swing.median(),
  "pct_days_daily_lt_em": g.apply(lambda x: (x.daily.abs()<x.em_daily).mean()*100),
  "pct_days_intra_lt_em": g.apply(lambda x: (x.intraday.abs()<x.em_intra).mean()*100),
})
yearly.round(3).to_csv(OUT/"ch5_yearly.csv")
# top/bottom days 2023-2026
new = r.loc["2023-01-30":]
for col in ["daily","intraday"]:
    t = pd.concat([new.nlargest(10,col), new.nsmallest(10,col)])[[col,"vix_prev_close","vix_open","swing"]]
    t.round(3).to_csv(OUT/f"ch5_extreme_{col}_2023_2026.csv")
# whole-history extremes
for col in ["daily","intraday"]:
    t = pd.concat([r.nlargest(10,col), r.nsmallest(10,col)])[[col,"vix_prev_close","vix_open"]]
    t.round(3).to_csv(OUT/f"ch5_extreme_{col}_1993_2026.csv")
r.to_csv(OUT/"spy_daily_derived.csv")
json.dump(res, open(OUT/"ch5_stats.json","w"), indent=1, default=float)
print(json.dumps({k:{kk:vv for kk,vv in v.items() if kk in ("n_days","book_count","pct_abs_lt_1sd_realized","realized_vol_ann","mean_vix")} for k,v in res.items()}, indent=1, default=float))
print(json.dumps({k: {c: {m: round(res[k][c][m],3) for m in ["median","pct_pos","pct_neg","n_pos","n_neg","n_flat","pct_within_1","excess_kurtosis"]} for c in ["daily","intraday"]} for k in res}, indent=1))
print(yearly.round(2).tail(8))
