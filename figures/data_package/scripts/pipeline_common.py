"""Shared paths and loaders for the book's data package (scripts 01-08).

Folders (all under figures/, all git-ignored, rebuilt by the scripts):
  figures/data/cache/data_package/   downloads written by 01_download.py
  figures/out/data_package/results/  CSV / JSON results written by 02-04, 06-08
  figures/out/data_package/charts/   PNG charts written by 05_charts.py
Run the scripts from any folder; every path is relative to this file.
"""
import pathlib, numpy as np, pandas as pd
FIG = pathlib.Path(__file__).resolve().parents[2]            # figures/
D = FIG / "data" / "cache" / "data_package"
OUT = FIG / "out" / "data_package" / "results"
C = FIG / "out" / "data_package" / "charts"
for _p in (D, OUT, C):
    _p.mkdir(parents=True, exist_ok=True)
END = "2026-10-31"
def yf(name):
    d = pd.read_csv(D/f"{name}_daily.csv", index_col=0, parse_dates=True)
    return d.loc[:END]
def cboe(sym):
    d = pd.read_csv(D/f"{sym}_History.csv")
    d["DATE"] = pd.to_datetime(d["DATE"], format="%m/%d/%Y")
    d = d.set_index("DATE").sort_index()
    d.columns = [c.title() for c in d.columns]
    return d.loc[:END]
def spy_returns():
    s = yf("SPY")
    out = pd.DataFrame(index=s.index)
    out["daily"] = s["Adj Close"].pct_change()*100
    out["intraday"] = (s["Close"]/s["Open"]-1)*100
    out["overnight"] = ((1+out.daily/100)/(1+out.intraday/100)-1)*100
    out["swing"] = (s["High"]-s["Low"])/s["Open"]*100
    out["open"], out["close"] = s["Open"], s["Close"]
    return out.iloc[1:]
