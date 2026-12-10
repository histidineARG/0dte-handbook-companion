"""Chapter 2 example metrics for SPY (total return via adjusted close; price via close). Risk-free = 0 for simplicity
(stated in text); drawdowns on both bases."""
import json, numpy as np, pandas as pd
from pipeline_common import *
s = yf("SPY")
def dd(series):
    peak = series.cummax(); d = series/peak-1; t = d.idxmin(); p = series.loc[:t].idxmax()
    return float(d.min()*100), str(p.date()), str(t.date())
out = {}
for lab,(a,b) in {"1993_2026":("1993-01-29","2026-10-30"),"2023_2026":("2023-01-27","2026-10-30")}.items():
    tr = s["Adj Close"].loc[a:b]; r = tr.pct_change().dropna()
    yrs = (tr.index[-1]-tr.index[0]).days/365.25
    cagr = (tr.iloc[-1]/tr.iloc[0])**(1/yrs)-1; vol = r.std()*np.sqrt(252)
    down = np.sqrt((np.minimum(r,0)**2).mean())*np.sqrt(252)
    mdd = dd(tr)
    out[lab] = {"cagr_pct":cagr*100,"vol_pct":vol*100,"sharpe_rf0":cagr/vol,"sortino_rf0":cagr/down,
                "maxdd_total_return_pct":mdd[0],"peak":mdd[1],"trough":mdd[2],"calmar":cagr*100/abs(mdd[0])}
out["gfc_price_dd"] = dd(s.Close.loc["2007-01-01":"2009-12-31"])
out["gfc_tr_dd"] = dd(s["Adj Close"].loc["2007-01-01":"2009-12-31"])
out["covid_price_dd"] = dd(s.Close.loc["2020-01-01":"2020-12-31"])
out["covid_tr_dd"] = dd(s["Adj Close"].loc["2020-01-01":"2020-12-31"])
out["2022_tr_dd"] = dd(s["Adj Close"].loc["2021-12-01":"2022-12-31"])
out["2025_tr_dd"] = dd(s["Adj Close"].loc["2025-01-01":"2025-12-31"])
json.dump(out, open(OUT/"spy_metrics.json","w"), indent=1); print(json.dumps(out, indent=1))
