# Data package: the scripts behind Chapters 1, 2, 5, 7, 9 and 12

Educational use only; nothing here is investment advice. These nine scripts rebuild the numbers and the print charts that the
Second Edition takes from public data: Chapter 5 (SPY statistics, implied versus realized variance), Chapter 7 (model-priced iron
butterfly and iron condor results and Kelly sizing), Chapter 2 (beta table and SPY metrics) and the S&P 500 volatility panel that
Chapters 9 and 12 cite. The book names them as `scripts/01_download.py` and so on, "of the data package". In this repository the
package folder is `figures/data_package/`, so the book's `scripts/` is `figures/data_package/scripts/`.

Data sources: Yahoo Finance through `yfinance` (SPY, QQQ, ^GSPC and the 13-ticker beta universe) and the Cboe Global Indices
history files (VIX, VIX9D, VIX1D). The data end date is 2026-10-31 (the last session used by the book is 2026-10-30).

## Run order

```bash
pip install -r requirements-tested.txt -r requirements-research.txt
python figures/data_package/scripts/01_download.py        # network: Yahoo Finance and Cboe
python figures/data_package/scripts/02_ch5_stats.py
python figures/data_package/scripts/03_vrp.py
python figures/data_package/scripts/04_structures_kelly.py
python figures/data_package/scripts/04b_sensitivity.py    # optional: edge and Kelly versus volatility and cost
python figures/data_package/scripts/05_charts.py          # 300-dpi print charts
python figures/data_package/scripts/06_worked_examples.py
python figures/data_package/scripts/07_beta_table.py      # network: downloads 13 tickers
python figures/data_package/scripts/08_spy_metrics.py
```

| Script | Needs | Writes (all under `figures/out/data_package/`, git-ignored) |
|---|---|---|
| `01_download.py` | network | downloads in `figures/data/cache/data_package/` (git-ignored) |
| `02_ch5_stats.py` | 01 | `results/ch5_stats.json`, `ch5_yearly.csv`, `ch5_extreme_*.csv`, `spy_daily_derived.csv` |
| `03_vrp.py` | 01 | `results/vrp_stats.json`, `vrp30_yearly.csv`, `vrp1d_yearly.csv`, `event_days.csv`, `vix1d_monthly.csv`, `spx_vol_panel.csv` |
| `04_structures_kelly.py` | 03 | `results/structures_kelly.json`, `kelly_curves.npy` |
| `04b_sensitivity.py` | 03, 04 | `results/sensitivity.json` |
| `05_charts.py` | 02, 03, 04 | `charts/fig5-01_...` to `fig5-08_...`, `fig7-01_kelly_growth.png`, `fig7-02_fly_vs_condor_payoff.png` |
| `06_worked_examples.py` | 01, 04 | `results/worked_examples.json` |
| `07_beta_table.py` | network | `results/beta_table_2026.csv`, `data` cache `beta_universe_prices.csv` |
| `08_spy_metrics.py` | 01 | `results/spy_metrics.json` |
| `pipeline_common.py` | | shared folders and loaders (not run by itself) |

`04_structures_kelly.py` prices one-day iron butterflies and iron condors with Black-Scholes at the VIX1D opening value
(r = q = 0, T = 1/252, no skew) and an assumed cost of 0.10 index points per leg. Every option value is **modeled**, not a quote.

## Reproducing the book's numbers

* Charts: all ten PNG files written by `05_charts.py` were byte-identical to the book's files when this package was checked on
  2026-12-10 against a fresh download.
* Results: the CSV and JSON files for Chapter 7 (`structures_kelly.json`, `sensitivity.json`), the volatility panel and the
  variance-risk-premium tables were byte-identical too. Results that use Yahoo's adjusted close (`ch5_stats.json`,
  `ch5_yearly.csv`, `spy_metrics.json`, `worked_examples.json`) agree to about 7 significant digits, but Yahoo restates adjusted
  history, so a few second-decimal values can move on a new download (for example the share of positive overnight returns
  shifted from 56.32% to 56.40% for the full window). Re-running later also adds nothing after the cutoff: every loader stops
  at the data end date.
* The offline tests do not download anything. `tests/test_data_package_and_diagrams.py` runs scripts 02 to 06 and 08 on
  synthetic price files and checks that they write the expected files.

## Not included

`09_build_docx.py` (it assembles the manuscript file; it has nothing to do with the data) and the downloaded and generated files.
