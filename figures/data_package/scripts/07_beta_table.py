"""Chapter 2 beta table refresh: 2-year daily betas vs SPY to 2026-10-30 (Yahoo Finance)."""
import numpy as np, pandas as pd
from pipeline_common import *
import yfinance as yfin
tk = ["SPY","QQQ","IWM","AAPL","MSFT","NVDA","TSLA","AMZN","META","GLD","TLT","SPXL","SPXS"]
px = yfin.download(tk, start="2024-10-30", end="2026-10-31", auto_adjust=True, progress=False)["Close"]
px.to_csv(D/"beta_universe_prices.csv")
r = px.pct_change().dropna()
out = pd.DataFrame({"beta_vs_SPY_2y": [np.cov(r[t], r.SPY)[0,1]/r.SPY.var() for t in tk],
                    "ann_vol_pct": [r[t].std()*np.sqrt(252)*100 for t in tk],
                    "corr_with_SPY": [r[t].corr(r.SPY) for t in tk]}, index=tk).round(2)
out.to_csv(OUT/"beta_table_2026.csv"); print(out, len(r))
