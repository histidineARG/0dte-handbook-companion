"""Download public daily data for the 0DTE Handbook 2026 Edition.
Sources:
  - Cboe Global Indices historical CSVs (VIX, VIX9D, VIX1D):
    https://cdn.cboe.com/api/global/us_indices/daily_prices/<SYM>_History.csv
  - Yahoo Finance via yfinance (SPY, ^GSPC, QQQ): unadjusted OHLC + Adj Close.
End date: 2026-10-31 (inclusive). Run: python figures/data_package/scripts/01_download.py
Files are written to figures/data/cache/data_package/ (git-ignored).
"""
import pathlib, urllib.request, datetime as dt
import pandas as pd, yfinance as yf
D = pathlib.Path(__file__).resolve().parents[2] / "data" / "cache" / "data_package"; D.mkdir(parents=True, exist_ok=True)
END = "2026-11-01"  # yfinance end is exclusive
for sym in ["VIX", "VIX9D", "VIX1D"]:
    url = f"https://cdn.cboe.com/api/global/us_indices/daily_prices/{sym}_History.csv"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    (D / f"{sym}_History.csv").write_bytes(urllib.request.urlopen(req).read())
    print("saved", sym)
for tk, start in [("SPY", "1993-01-01"), ("^GSPC", "1990-01-01"), ("QQQ", "1999-03-01")]:
    df = yf.download(tk, start=start, end=END, auto_adjust=False, progress=False, actions=True)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    out = D / f"{tk.replace('^','')}_daily.csv"
    df.to_csv(out); print("saved", tk, df.index.min().date(), df.index.max().date(), len(df))
(D / "DOWNLOADED_AT.txt").write_text(dt.datetime.now().isoformat())
