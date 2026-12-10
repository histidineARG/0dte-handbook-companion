# Research archive: chapter notebooks and figure scripts

Educational use only; nothing here is investment advice. The Second Edition cites two kinds of "archived research references": the chapter notebooks in `notebooks/chapters/` (old 24-chapter numbering in the file names) and the figure scripts in `figures/scripts/`. A third group, the nine scripts of the book's data package, is in `figures/data_package/` (see [below](#data-package-figuresdata_package)). This page lists every file, what it needs and whether it runs. All numbers the scripts print are public-data or modeled results; option values labelled MODEL are Black-Scholes values, not quotes.

## Running

```bash
pip install -r requirements-tested.txt -r requirements-research.txt   # or: pip install -e '.[research]'
python figures/scripts/fig4-09_spx_0dte_volume_cboe.py                 # offline, reads a committed CSV
jupyter lab notebooks/chapters/ch12_0dte_volume_majority_of_spx.ipynb
```

* Python 3.12. The notebooks find the repository root through `pyproject.toml` and put `figures/scripts` on the path.
* **Network:** scripts marked "runs (network)" download daily history from Yahoo Finance (`yfinance`) and Cboe index CSVs (VIX, VIX9D, VIX1D) the first time and cache it in `figures/data/cache/` (git-ignored). Data end date: `FIG_END` (default 2026-10-30); `FIG_REFRESH=1` forces a new download. Yahoo Finance data is subject to Yahoo's terms (personal use).
* Output goes to `figures/out/` (PNG, SVG and `figure_stats.json`; git-ignored).
* The offline test suite never downloads anything. It checks syntax, imports, file references and that no private strings appear in these folders (`tests/test_research_archive.py`); one test renders Figure 4-9 offline when pandas and matplotlib are installed. `tests/test_data_package_and_diagrams.py` runs the data-package scripts on synthetic prices, renders every diagram script and unit-tests the covered-call model, all with sockets blocked.

## What "needs your own data" means

Some figures were first built from end-of-day option-chain files that are not part of this repository and cannot be redistributed. The code that reads them is included as `figures/scripts/own_chains.py` so you can see the method. Without the files it prints `SKIPPED: requires your own data ...` (notebooks and scripts continue) or, when you call a reader directly, raises `MissingOwnData` with the file name. To use your own files, put CSVs in `figures/data/own/chains/` (git-ignored) or set `HANDBOOK_OWN_DATA_DIR`. Files read (names only; the exact columns are the ones `own_chains.py` accesses):

| File | One row per | Main columns used |
|---|---|---|
| `short_premium_daily.csv` | next-day expiry x underlying (SPXW, SPY, QQQ) | `date`, `entry_date`, `expiry`, `underlying`, `prev_close`, `close`, `implied_move`, `atm_iv`, `vix_entry`, and per structure (`put_vert`, `call_vert`, `condor`, `bfly`, `strangle`) `_pnl`, `_pnl_mid`, `_win`, `_max_loss` |
| `underlying_daily.csv` | date x symbol | `date`, `symbol`, `close` |
| `gaps_daily.csv` | session x SPX/SPY/QQQ | `date`, `symbol`, `overnight_gap_pct`, `open_to_close_pct`, `close_to_close_pct` |
| `chain_delta_map_daily.csv` | entry date x root x right x target delta | strike, stored delta, distance in % and in straddles |
| `verification_events.csv`, `verification_beta_2y.csv`, `mag7_beta.csv` | cross-check tables | optional; used only by comparison cells |

A trade in these figures is an **end-of-day proxy for 0DTE**: enter at the prior close into the next-day expiry and settle at the close, so the position carries the overnight gap. For every own-data figure there is a public `*_model` script (Black-Scholes on public S&P 500 and VIX data, flat volatility, no skew, illustrative costs) that needs no option data; the notebooks run it right after the own-data cell. The structure definitions (for example 0.10 delta verticals) are the book's study definitions, not anyone's trading settings.

## Notebooks (`notebooks/chapters/`)

Committed without outputs. The file names keep the old numbering; the book column gives the Second Edition chapter that cites each one. Chapter 9 cites ch11 and "ch12_… to ch18_…" (one notebook per section); all of them are included.

| Notebook | Book chapter | Needs |
|---|---|---|
| `ch01_introduction.ipynb` | 1 | public data (network) or offline; runs |
| `ch02_performance_metrics.ipynb` | 2 | optional cross-check cell needs your own data |
| `ch03_investment_strategies.ipynb` | 3 | public data (network) or offline; runs |
| `ch04_option_trading_basics.ipynb` | 4 | public data (network) or offline; runs |
| `ch05_spy_past_30_years.ipynb` | 5 | optional cross-check cell needs your own data |
| `ch06_return_boosters.ipynb` | 6 | public data (network) or offline; runs |
| `ch07_0dte_roi_booster.ipynb` | 7 | public data (network) or offline; runs |
| `ch11_how_the_0dte_market_changed.ipynb` | 9 | public data (network) or offline; runs |
| `ch12_0dte_volume_majority_of_spx.ipynb` | 9 | public data (network) or offline; runs |
| `ch13_more_underlyings_daily_expirations.ipynb` | 9 | public data (network) or offline; runs |
| `ch14_vix1d_one_day_volatility_index.ipynb` | 9 | public data (network) or offline; runs |
| `ch15_xsp_and_smaller_spx_contracts.ipynb` | 9 | public data (network) or offline; runs |
| `ch16_near_24x5_trading_hours.ipynb` | 9 | public data (network) or offline; runs |
| `ch17_end_of_pattern_day_trader_rule.ipynb` | 9 | public data (network) or offline; runs |
| `ch18_broker_changes.ipynb` | 9 | public data (network) or offline; runs |
| `ch19_stress_test_aug_5_2024.ipynb` | 10 | comparison cell needs your own data |
| `ch20_did_0dte_make_markets_fragile.ipynb` | 10 | public data (network) or offline; runs |
| `ch21_bull_regime_bias_0dte_win_rates.ipynb` | 11 | most sections need your own data; the public model figure runs |
| `ch22_presidential_statements_gaps_swings.ipynb` | 12 | option-structure sections need your own data; gap, event and model sections run |
| `ch23_mag7_concentration_beta_strikes.ipynb` | 13 | delta-strike sections need your own data; beta, correlation and model sections run |

The same folder also holds the two Chapter 16 example notebooks that used to sit in `notebooks/ch24/`.
They are paper-trading examples, not archived research, and are described in
[CHAPTER_SCRIPTS.md](CHAPTER_SCRIPTS.md#chapter-16-examples-from-research-to-paper-trading):

| Notebook | Book chapter | Needs |
|---|---|---|
| `ch24_ex1_spxw_chain_delta_iv.ipynb` | 16 | runs offline (synthetic demo by default); the validator executes it |
| `ch24_ex2_paper_iron_condor.ipynb` | 16 | runs offline (synthetic demo, dry run by default); the validator executes it |

Each notebook ran end to end on Python 3.12 with network access; every `SKIPPED` message came from a missing own-data file. Removed from the originals: tables that compared the book's claims with recomputed values, links to internal draft files and to notebooks that are not in this repository, and review notes.

## Figure scripts (`figures/scripts/`)

Shared modules: `common.py` (downloads, cache, print style, `figure_stats.json`), `book.py` (notebook helpers: `figure()`, loaders), `public_equity.py` (public daily price helpers for Chapters 12 and 13), `model_options.py` (Black-Scholes one-day structures from public data), `own_chains.py` (own-data analysis, see above), `covered_call_compare.py` (the fixed-rule 0DTE and 1DTE covered-call model behind Figure 6-9). Public data committed in `figures/data/public/`: `cboe_spx_0dte_volume.csv` (published Cboe figures with source URLs), `presidential_events.csv` and `tariff_events.csv` (market-moving events, one source URL per row), `mag7_correlation_matrices.csv` (correlations only), `fig15-06_condor_inputs.json` (invented legs for Figure 15-6).

| Script | Status | What it draws |
|---|---|---|
| `fig14-01_teaching_architecture.py` | runs offline | Fig 14-1 (2026 edition): teaching architecture of the code / observation / human-action workflow. Pure diagram, no data. |
| `fig14-02_validation_stages.py` | runs offline | Fig 14-2 (2026 edition): from research to a supervised live decision, with the gate between stages. Pure diagram. |
| `fig15-01_paper_architecture.py` | runs offline | Fig 15-1 (2026 edition): the advanced local paper workflow. Pure diagram. |
| `fig15-06_offline_condor_preview.py` | runs offline | Fig 15-6 (2026 edition): offline iron-condor teaching preview from the invented legs in `figures/data/public/fig15-06_condor_inputs.json` (credit USD 200, maximum loss USD 300, breakevens 93 / 107). Not a broker screen. |
| `fig15-a_readonly_network.py` | runs offline | Fig 15-A (2026 edition): reference network diagram for a remote read-only query (topology only). Pure diagram. |
| `fig16-01_paper_confirmation.py` | runs offline | Fig 16-1 (2026 edition): paper confirmation and reconciliation flow. Pure diagram. |
| `fig16-b_synthetic_readonly.py` | runs offline | Fig 16-B (2026 edition): synthetic read-only query layout with invented fields; nothing is connected. |
| `fig16-c_synthetic_stock_preview.py` | runs offline | Fig 16-C (2026 edition): fictional stock-instruction preview with invented values; no broker connection. |
| `fig17-01_guardrail_layers.py` | runs offline | Fig 17-1 (2026 edition): the layers of checks before a paper order (intended checks, not guarantees). Pure diagram. |
| `fig18-01_teaching_day.py` | runs offline | Fig 18-1 (2026 edition): teaching day, ET schedule with Central Time reference. Pure diagram. |
| `fig18-02_synthetic_dashboard.py` | runs offline | Fig 18-2 (2026 edition): synthetic teaching dashboard; every value is invented (net liquidation USD 250,000, snapshot 15:40 ET). Also writes the values to `figures/out/`. |
| `fig21-01_regime_hit_rates.py` | needs your own data | Fig 21-01 (2026 edition, new): how often the next-day SPX move stayed inside the implied move, by trend x |
| `fig21-01_regime_hit_rates_model.py` | runs (network) | Fig 21-01 MODEL (book Figure 11-1): how often the next-day S&P 500 move stayed inside the modeled |
| `fig21-02_win_rate_by_regime.py` | needs your own data | Fig 21-02 (2026 edition, new): win rate and mean P/L of five short-premium structures on SPXW next-day |
| `fig21-02_win_rate_by_regime_model.py` | runs (network) | Fig 21-02 MODEL (book Figure 11-2): win rate and mean P/L of five next-day short-premium structures |
| `fig21-03_tail_losses_by_regime.py` | needs your own data | Fig 21-03 (2026 edition, new): tail losses of SPXW next-day short-premium structures by trend x VIX regime: |
| `fig21-03_tail_losses_by_regime_model.py` | runs (network) | Fig 21-03 MODEL (book Figure 11-3): 5th-percentile and worst-day P/L (points at SPX 5,000) of the five |
| `fig22-01_tariff_gap_by_timing.py` | runs (network) | Fig 22-01 (2026 edition, new): SPX overnight gap and open-to-close move on tariff event days, by when the |
| `fig22-02_tariff_structure_pnl.py` | needs your own data | Fig 22-02 (2026 edition, new): SPXW next-day short-premium results on tariff event days vs other days, |
| `fig22-02_tariff_structure_pnl_model.py` | runs (network) | Fig 22-02 MODEL (book Figure 12-5): modeled next-day short premium on tariff-event sessions vs all other |
| `fig22-03_straddle_vs_realized_shock_days.py` | needs your own data | Fig 22-03 (2026 edition, new): the SPXW next-day ATM straddle quoted at the prior close versus the SPX |
| `fig22-03_straddle_vs_realized_shock_days_model.py` | runs (network) | Fig 22-03 MODEL (book Figure 12-6): modeled ATM straddle at the prior close vs the realised S&P 500 |
| `fig22-04_presidential_gap_by_timing.py` | runs (network) | Fig 22-04 (2026 edition, new): SPX move size on presidential-statement sessions versus all other sessions, |
| `fig22-05_presidential_strategy_outcomes.py` | needs your own data | Fig 22-05 (2026 edition, new): SPXW next-day short-premium results on presidential-statement sessions, split by |
| `fig22-05_presidential_strategy_outcomes_model.py` | runs (network) | Fig 22-05 MODEL (book Figure 12-2): modeled next-day short premium on presidential-statement sessions |
| `fig22-06_presidential_straddle_vs_realized.py` | needs your own data | Fig 22-06 (2026 edition, new): the ten largest SPX moves on presidential-statement sessions that have a |
| `fig22-06_presidential_straddle_vs_realized_model.py` | runs (network) | Fig 22-06 MODEL (book Figure 12-3): modeled ATM straddle at the prior close vs the realised S&P 500 |
| `fig23-01_delta_strike_distance.py` | needs your own data | Fig 23-01 (2026 edition, new): where a delta-targeted SPXW strike sat in 2022 versus 2024-2026, from the |
| `fig23-01_delta_strike_distance_model.py` | runs (network) | Fig 23-01 MODEL (book Figure 13-4): distance from spot of the same-day SPX put and call at each target |
| `fig23-02_delta_itm_calibration.py` | needs your own data | Fig 23-02 (2026 edition, new): how often a delta-targeted SPXW next-day strike actually finished in the |
| `fig23-02_delta_itm_calibration_model.py` | runs (network) | Fig 23-02 MODEL (book Figure 13-5): share of delta-targeted same-day SPX strikes that finished in the money |
| `fig23-03_mag7_beta_correlation.py` | runs (network) | Fig 23-03 (2026 edition, new): Mag 7 betas and co-movement, 2018-2026, from public daily closes. |
| `fig23-04_mag7_correlation_matrix.py` | runs (network) | Fig 23-04 (2026 edition, new): pairwise correlation matrix of daily price returns |
| `fig3-01_tsla_price.py` | runs (network) | Fig 3-01 (1st ed. image2): TSLA closing price. Period extended 2013 -> latest. |
| `fig3-02_nvda_price.py` | runs (network) | Fig 3-02 (1st ed. image3): NVDA closing price. Period extended 2017 -> latest. |
| `fig3-03_strategy_comparison_table.py` | runs offline | Fig 3-03 (1st ed. image4): comparison of investment strategies (table from Ch. 3 |
| `fig4-01_long_call_payoff.py` | runs offline | Fig 4-01 (1st ed. image5): long call P/L at expiration. Book example: K=$50, premium $5. |
| `fig4-02_long_put_payoff.py` | runs offline | Fig 4-02 (1st ed. image6): long put P/L at expiration. Book example: K=$50, premium $5. |
| `fig4-03_short_call_payoff.py` | runs offline | Fig 4-03 (1st ed. image7): short call P/L at expiration. Book example: K=$50, premium $2. |
| `fig4-04_short_put_payoff.py` | runs offline | Fig 4-04 (1st ed. image8): short put P/L at expiration. Book example: K=$50, premium $2. |
| `fig4-05_greeks_by_strike.py` | runs offline | Fig 4-05: REPLACEMENT for 1st ed. image9 (thinkorswim option-chain screenshot with Greeks). |
| `fig4-06_time_value_table.py` | runs offline | Fig 4-06: REPLACEMENT for 1st ed. image11 (thinkorswim chain, SPY 420 strike, 0-4 DTE). |
| `fig4-07_multi0dte_call_time_value.py` | runs offline | Fig 4-07 (1st ed. image12): time value of 5 consecutive 0DTE calls vs one 4-DTE call. |
| `fig4-08_multi0dte_put_time_value.py` | runs offline | Fig 4-08 (1st ed. image13): time value of 5 consecutive 0DTE puts vs one 4-DTE put. |
| `fig4-09_spx_0dte_volume_cboe.py` | runs offline | Fig 4-09 PUBLIC (replaces the 1st-edition Tue/Thu volume chart, image10): SPX 0DTE options as a share of |
| `fig5-01_spy_intraday_hist.py` | runs (network) | Fig 5-01 (2026 edition, new): SPY open-to-close |
| `fig5-02_within_1sigma_by_year.py` | runs (network) | Fig 5-02 (2026 edition, new): share of days inside the VIX-implied 1-sigma move, by year, |
| `fig5-03_vix_vs_realized.py` | runs (network) | Fig 5-03 (2026 edition, new): VIX vs subsequently realised 21-day S&P 500 vol, monthly means. |
| `fig5-04_vrp_monthly.py` | runs (network) | Fig 5-04 (2026 edition, new): volatility risk premium (VIX minus forward realised vol), monthly. |
| `fig5-05_vix_rv_scatter.py` | runs (network) | Fig 5-05 (2026 edition, new): every day's VIX vs the realised vol of the next 21 days. |
| `fig5-06_vix1d_vs_realized.py` | runs (network) | Fig 5-06 (2026 edition, new): VIX1D at the open vs realised SPX open-to-close vol, monthly. |
| `fig5-07_standardized_moves.py` | runs (network) | Fig 5-07 (2026 edition, new): SPX open-to-close moves in units of the opening VIX1D sigma. |
| `fig5-08_swing_by_year.py` | runs (network) | Fig 5-08 (2026 edition, new): typical SPY intraday range by year. |
| `fig5-09_spy_total_return.py` | runs (network) | Fig 5-09 (1st ed. image14): SPY cumulative total return since inception (1993-01-29). |
| `fig5-10_spy_yearly_return.py` | runs (network) | Fig 5-10 (1st ed. image15): SPY calendar-year total return. 1993-2022 -> 1993-latest. |
| `fig5-11_treasury_10y_yield.py` | runs (network) | Fig 5-11 (1st ed. image16): 10-year U.S. Treasury yield, daily, 1962 -> latest. |
| `fig5-12_spy_sharpe_by_year.py` | runs (network) | Fig 5-12 (1st ed. image17): SPY Sharpe ratio by calendar year. |
| `fig5-13_spy_return_vs_drawdown.py` | runs (network) | Fig 5-13 (1st ed. image18): SPY yearly return vs that year's max drawdown. |
| `fig5-14_spy_monthly_return_hist.py` | runs (network) | Fig 5-14 (1st ed. image19): histogram of SPY monthly total returns. |
| `fig5-15_spy_monthly_return_box.py` | runs (network) | Fig 5-15 (1st ed. image20): box plot of SPY monthly total returns. |
| `fig5-16_spy_seasonality_box.py` | runs (network) | Fig 5-16 (1st ed. image21): SPY monthly return by calendar month (seasonality). |
| `fig5-17_spy_daily_return_hist.py` | runs (network) | Fig 5-17 (1st ed. image22): histogram of SPY daily (close-to-close) total returns. |
| `fig5-18_spy_daily_return_box.py` | runs (network) | Fig 5-18 (1st ed. image23): box plot of SPY daily total returns. |
| `fig5-19_spy_up_down_days.py` | runs (network) | Fig 5-19 (1st ed. image24): up, down and unchanged days per year (SPY close vs prior close). |
| `fig5-20_spy_overnight_hist.py` | runs (network) | Fig 5-20 (1st ed. image25): histogram of SPY overnight change (prior close -> open). |
| `fig5-21_spy_overnight_box.py` | runs (network) | Fig 5-21 (1st ed. image26): box plot of SPY overnight change. |
| `fig5-22_spy_gap_days.py` | runs (network) | Fig 5-22 (1st ed. image27): gap-up and gap-down days per year. Gap = open more than |
| `fig5-23_spy_intraday_hist.py` | runs (network) | Fig 5-23 (1st ed. image28): histogram of SPY intraday (open -> close) change. |
| `fig5-24_spy_intraday_box.py` | runs (network) | Fig 5-24 (1st ed. image29): box plot of SPY intraday change. |
| `fig5-25_vix_daily_close.py` | runs (network) | Fig 5-25 (1st ed. image30): VIX daily close, 1990 -> latest. |
| `fig5-26_daily_move_vs_vix.py` | runs (network) | Fig 5-26 (1st ed. image31): /SPY daily change/ vs prior-day VIX close. |
| `fig5-27_intraday_move_vs_vix.py` | runs (network) | Fig 5-27 (1st ed. image32): /SPY intraday change/ vs VIX at the open. |
| `fig5-28_vix_box.py` | runs (network) | Fig 5-28 (1st ed. image33): distribution of VIX daily closes (box plot), plus 2023-on. |
| `fig5-29_swing_vs_vix.py` | runs (network) | Fig 5-29 (1st ed. image34): SPY daily swing (high-low)/open vs VIX at the open. |
| `fig5-30_spy_qqq_total_return.py` | runs (network) | Fig 5-30 (1st ed. image35): SPY vs QQQ cumulative total return since QQQ's launch. |
| `fig5-31_spy_qqq_yearly_table.py` | runs (network) | Fig 5-31 (1st ed. image36): yearly SPY vs QQQ table (return, Sharpe, max drawdown, alpha, beta). |
| `fig5-32_qqq_yearly_beta.py` | runs (network) | Fig 5-32 (1st ed. image37): QQQ beta vs SPY, each calendar year (daily returns). |
| `fig5-33_qqq_vs_spy_annual_return.py` | runs (network) | Fig 5-33 (1st ed. image38): QQQ vs SPY annual return scatter. |
| `fig5-34_qqq_yearly_alpha.py` | runs (network) | Fig 5-34 (1st ed. image39): QQQ yearly alpha vs SPY. alpha = Rq - [Rf + beta (Rspy - Rf)]. |
| `fig5-35_qqq_vs_spy_max_drawdown.py` | runs (network) | Fig 5-35 (1st ed. image40): QQQ vs SPY yearly max drawdown scatter. |
| `fig5-36_qqq_vs_spy_sharpe.py` | runs (network) | Fig 5-36 (1st ed. image41): QQQ vs SPY yearly Sharpe ratio scatter. |
| `fig6-01_lump_vs_dca_5y.py` | runs (network) | Fig 6-01 (1st ed. image42): lump sum vs 5-year DCA, consecutive 5-year windows from 1993. |
| `fig6-02_lump_vs_dca_3y.py` | runs (network) | Fig 6-02 (1st ed. image43): lump sum vs 3-year DCA, consecutive 3-year windows from 1993. |
| `fig6-03_lump_vs_dca_1y.py` | runs (network) | Fig 6-03 (1st ed. image44): lump sum vs 1-year DCA, each calendar year from 1993. |
| `fig6-04_spy_dividends.py` | runs (network) | Fig 6-04 (1st ed. image45): SPY dividends per share by year and dividend yield |
| `fig6-05_drip_vs_no_drip.py` | runs (network) | Fig 6-05 (1st ed. image46): SPY with dividends reinvested (DRIP) vs dividends taken as cash. |
| `fig6-06_covered_call_payoff.py` | runs offline | Fig 6-06 (1st ed. image47, a third-party-style diagram): covered call P/L at expiration. |
| `fig6-07_covered_call_roll_schematic.py` | runs offline | Fig 6-07: REPLACEMENT for 1st ed. images 48-50 (thinkorswim order tickets for a covered call, |
| `fig6-08_daily_covered_call_model.py` | runs (network) | Fig 6-08 MODEL (replaces the end-of-day-quote version of 1st-ed. image51): the book's daily SPY covered-call |
| `fig6-08_daily_covered_call_model_book.py` | runs (network) | Fig 6-8 as printed in the 2026 edition: the same 1DTE covered-call model and published Cboe BXM / BXMW indices as the script above, in the print layout (reads the numbers recorded by the first script when `figure_stats.json` exists and reports any difference). |
| `fig6-09_0dte_1dte_comparison.py` | runs (network) | Fig 6-9 (2026 edition, new): fixed-rule 0DTE versus 1DTE covered-call models and SPY, Nov 10, 2022 to Oct 30, 2026, with the $0.02-per-sale haircut and the 0.85x / 1.00x / 1.15x volatility scenarios (model in `covered_call_compare.py`; also writes the numbers behind Tables 6-1 and 6-2). |
| `fig7-01_kelly_growth.py` | runs (network) | Fig 7-01 (2026 edition, new): expected log growth vs bet size for model-priced 0DTE SPX |
| `fig7-02_fly_vs_condor_payoff.py` | runs offline | Fig 7-02 (2026 edition, new): expiry P/L in sigma units, iron fly vs ~10-delta iron condor, |
| `fig7-02_fly_vs_condor_payoff_book.py` | runs offline | Fig 7-1 as printed in the 2026 edition: the same iron butterfly and iron condor normal-model payoff in the monochrome print layout (legend below the plot). |
| `fig7-03_iron_butterfly_risk_profile.py` | runs (network) | Fig 7-03 (1st ed. images 53+54): SPY iron butterfly 445/450/450/455, credit $2.81. |
| `fig7-04_iron_condor_risk_profile.py` | runs (network) | Fig 7-04 (1st ed. images 55+56): SPY iron condor 443/447/453/457, credit $1.01. |

## Data package (`figures/data_package/`)

The book cites nine scripts of "the data package" as `scripts/01_download.py` to `scripts/08_spy_metrics.py` (Chapters 1, 2, 5, 7, 9 and 12); in this repository they are in `figures/data_package/scripts/`. They download public Yahoo Finance and Cboe history, recompute the book's Chapter 5 statistics, the implied-versus-realized variance tables, the model-priced iron butterfly and iron condor results with Kelly sizing, the Chapter 2 beta table and SPY metrics, and draw ten print charts. Run order, outputs and the comparison with the book's files are in [figures/data_package/README.md](../figures/data_package/README.md).

| Script | Status | What it does |
|---|---|---|
| `01_download.py` | runs (network) | Downloads SPY, QQQ and ^GSPC (Yahoo Finance) and VIX, VIX9D and VIX1D (Cboe) to `figures/data/cache/data_package/`. |
| `02_ch5_stats.py` | needs 01 | Chapter 5 statistics of SPY daily, overnight, intraday and swing moves for the first-edition window and the full window. |
| `03_vrp.py` | needs 01 | Implied variance (VIX, VIX1D) against subsequently realized variance, 30-day and one-day horizons. |
| `04_structures_kelly.py` | needs 03 | Model-priced one-day iron butterflies and iron condors, 2022-05-16 to 2026-10-30, and Kelly sizing (Black-Scholes at the VIX1D open, assumed cost per leg). |
| `04b_sensitivity.py` | needs 03, 04 | Edge and Kelly fraction against the volatility assumption and cost. |
| `05_charts.py` | needs 02, 03, 04 | The print charts for Chapters 5 and 7 (300 dpi PNG). |
| `06_worked_examples.py` | needs 01, 04 | The Chapter 7 worked examples: beta-weighted delta, Greek targets, Kelly. |
| `07_beta_table.py` | runs (network) | Chapter 2 two-year betas against SPY for 13 tickers. |
| `08_spy_metrics.py` | needs 01 | Chapter 2 SPY CAGR, volatility, Sharpe, Sortino and drawdown examples. |

`pipeline_common.py` holds the shared folders and loaders. Outputs go to `figures/out/data_package/` and downloads to `figures/data/cache/data_package/`; both are git-ignored.

## Matching the book's images

The diagram scripts reproduce the book's PNG files pixel for pixel (largest per-channel difference 1 of 255, checked on 2026-12-10) when run with the matplotlib version that drew them: 3.9.4 for Figures 6-8, 6-9, 14-1, 14-2, 17-1, 18-1 and 18-2; 3.11.2 (the version pinned in `requirements-tested.txt`) for Figures 7-1, 15-1, 15-6, 15-A, 16-1, 16-B and 16-C. Another version moves text by a few pixels, so the images then differ in size by up to about 15 pixels, but the content is the same. The byte values of a PNG always differ because the file records the matplotlib version.

## Not included

| Item | Reason |
|---|---|
| `figures/scripts/fig4-09_0dte_volume_tue_thu.py` | Needs daily option-volume files that cannot be redistributed. The book cites `fig4-09_spx_0dte_volume_cboe.py` instead (included, offline). |
| `figures/scripts/fig6-08_daily_covered_call.py` | Needs end-of-day SPY option quotes. The book cites `fig6-08_daily_covered_call_model.py` instead (included, modeled premiums). |
| `figures/data_package/scripts/09_build_docx.py` | Assembles the manuscript file from the chapter text; it holds no data or analysis, so it is not part of the package. |
| Figures 15-4, 16-2 and 16-D to 16-G, the screenshots of Figures 15-8 to 15-10 and the notebooks of the real paper sessions | They show Interactive Brokers paper-session output and delayed market data, which cannot be redistributed or verified free of account details. The book prints them as images only. The scripts that build the diagram-only figures (14-1, 14-2, 15-1, 15-6, 15-A, 16-1, 16-B, 16-C, 17-1, 18-1, 18-2) are included. |
| Systemd and other unattended launch templates, live-trading switches | Outside the paper-only, offline-first scope of this package. |
| Figure PNG/SVG files and cached downloads | Rebuilt by running the scripts. |
