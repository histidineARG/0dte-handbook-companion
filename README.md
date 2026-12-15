<p align="center"><img src="docs/assets/book-cover-ed2.jpg" alt="The 0DTE Options Handbook, Second Edition, by Bill Cui, PhD" width="320"></p>

<p align="center">
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/License-MIT-blue.svg"></a>
  <a href="https://github.com/histidineARG/0dte-handbook-companion/releases"><img alt="Release v0.1.0-rc8" src="https://img.shields.io/badge/release-v0.1.0--rc8-brightgreen.svg"></a>
  <a href="https://www.python.org/downloads/"><img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776AB.svg?logo=python&amp;logoColor=white"></a>
  <a href="https://jupyter.org/"><img alt="Jupyter" src="https://img.shields.io/badge/Jupyter-Notebook-F37626.svg?logo=jupyter&amp;logoColor=white"></a>
  <a href="https://0dteoption.com"><img alt="Website 0dteoption.com" src="https://img.shields.io/badge/website-0dteoption.com-111111.svg"></a>
</p>

<p align="center">
  <a href="https://0dteoption.com/"><strong>Book Website</strong></a>
  &nbsp;·&nbsp;
  <a href="https://www.amazon.com/dp/B0HVMXMPZM"><strong>Kindle Edition</strong></a>
  &nbsp;·&nbsp;
  <a href="https://www.amazon.com/dp/B0HVMRJQVH"><strong>Paperback Edition</strong></a>
  &nbsp;·&nbsp;
  <a href="https://0dteoption.com/calculator/"><strong>Free 0DTE Calculator</strong></a>
  <br>
  <a href="https://0dteoption.com/zh/"><strong>中文版（简体 + 繁体电子版）</strong></a>
  &nbsp;·&nbsp;
  <a href="https://0dteoption.com/spx-spy/"><strong>SPX vs. SPY 0DTE Guide</strong></a>
  &nbsp;·&nbsp;
  <a href="https://youtu.be/rrSEB7UHfHA"><strong>YouTube Video (SPX 0DTE Options Explained)</strong></a>
</p>

> [!WARNING]
> For educational purposes only; not investment advice. Options involve substantial risk and are not suitable for every investor.

# The 0DTE Options Handbook — Second Edition companion code

By Bill Cui, PhD · *Strategies, Risk Management, and AI-Assisted Workflows*.

The Second Edition connects market evidence and options strategies with portfolio-risk analysis, selected Python learning calculations, and human-reviewed AI/IBKR workflow examples.

**[Buy Kindle on Amazon](https://www.amazon.com/dp/B0HVMXMPZM) · [Buy Paperback on Amazon](https://www.amazon.com/dp/B0HVMRJQVH)**

**[Read a free sample](https://0dteoption.com/sample/?utm_source=github&utm_medium=readme&utm_campaign=second_edition) · [See what changed in the Second Edition](https://0dteoption.com/whats-new/?utm_source=github&utm_medium=readme&utm_campaign=second_edition)**

The book and this public preview of the companion code are separate. No book purchase, receipt, email signup or GitHub account is required to download the code. Start with the documented offline learning path; it does not require a broker account. The notebooks cover selected calculations, not every dataset or result in the book.

**Free 0DTE Calculator: [Interactive 0DTE Payoff Calculator](https://0dteoption.com/calculator/).**

Book website: [0dteoption.com](https://0dteoption.com/) · [Reader resources](https://0dteoption.com/resources/)

**Chinese Digital Edition:** [中文版（简体 + 繁体电子版）](https://0dteoption.com/zh/) by Bill Cui.

## Notebook directory

Every `.ipynb` file in this repository is listed below. The badge opens that file on Google Colab from `main`.

The offline labs import `handbook_ibkr` from `src/` ([`notebooks/strategies/00_common_combos_payoff_orders.ipynb`](notebooks/strategies/00_common_combos_payoff_orders.ipynb) and [`notebooks/strategies/01_portfolio_theta_beta_delta.ipynb`](notebooks/strategies/01_portfolio_theta_beta_delta.ipynb)). A local clone is the primary supported path: Python 3.12, a virtual environment outside this directory, and `requirements-tested.txt`, as in [Start offline](#start-offline). Colab loads the notebook only, so those imports need a first setup cell that clones the repo and installs that requirements file, then a working directory inside the clone (the labs walk upward until they find `pyproject.toml`):

```python
!git clone https://github.com/histidineARG/0dte-handbook-companion.git
%cd 0dte-handbook-companion
!pip install -r requirements-tested.txt
```

The read-only notebook and the Chapter 16 examples also import `handbook_ibkr` from `src/`. They stay offline unless you follow the Paper-only steps later in this file on your own machine. Opening a badge does not start a broker session. The other notebooks under `notebooks/chapters/` are the [research archive](#research-archive-chapter-notebooks-and-figure-scripts): they import helpers from `figures/scripts` and, for a full run, need `requirements-research.txt` and network access.

| Notebook | Path | Open in Colab |
| --- | --- | --- |
| Common combos: expiry P/L and ib_async order objects (rev7) | [`notebooks/strategies/00_common_combos_payoff_orders.ipynb`](notebooks/strategies/00_common_combos_payoff_orders.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/strategies/00_common_combos_payoff_orders.ipynb) |
| Whole-portfolio Theta and beta-weighted Delta | [`notebooks/strategies/01_portfolio_theta_beta_delta.ipynb`](notebooks/strategies/01_portfolio_theta_beta_delta.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/strategies/01_portfolio_theta_beta_delta.ipynb) |
| 02 · Read-only Paper TWS / IB Gateway: connection, quotes and Greeks | [`notebooks/connectivity/02_readonly_tws_quotes_greeks.ipynb`](notebooks/connectivity/02_readonly_tws_quotes_greeks.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/connectivity/02_readonly_tws_quotes_greeks.ipynb) |
| Chapter 1 — Introduction | [`notebooks/chapters/ch01_introduction.ipynb`](notebooks/chapters/ch01_introduction.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch01_introduction.ipynb) |
| Chapter 2 — Performance Metrics | [`notebooks/chapters/ch02_performance_metrics.ipynb`](notebooks/chapters/ch02_performance_metrics.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch02_performance_metrics.ipynb) |
| Chapter 3 — Investment Strategies, Hypotheses, and Analysis Tools | [`notebooks/chapters/ch03_investment_strategies.ipynb`](notebooks/chapters/ch03_investment_strategies.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch03_investment_strategies.ipynb) |
| Chapter 4 — Option Trading Basics | [`notebooks/chapters/ch04_option_trading_basics.ipynb`](notebooks/chapters/ch04_option_trading_basics.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch04_option_trading_basics.ipynb) |
| Chapter 5 — SPY in the Past 30 Years (Edition 2: the past 33 years) | [`notebooks/chapters/ch05_spy_past_30_years.ipynb`](notebooks/chapters/ch05_spy_past_30_years.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch05_spy_past_30_years.ipynb) |
| Chapter 6 — Return Boosters for SPY | [`notebooks/chapters/ch06_return_boosters.ipynb`](notebooks/chapters/ch06_return_boosters.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch06_return_boosters.ipynb) |
| Chapter 7 — 0DTE: The Ultimate ROI Booster | [`notebooks/chapters/ch07_0dte_roi_booster.ipynb`](notebooks/chapters/ch07_0dte_roi_booster.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch07_0dte_roi_booster.ipynb) |
| Chapter 11 — 2023–2026: How the 0DTE Market Changed (overview) | [`notebooks/chapters/ch11_how_the_0dte_market_changed.ipynb`](notebooks/chapters/ch11_how_the_0dte_market_changed.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch11_how_the_0dte_market_changed.ipynb) |
| Chapter 12 — Volume: 0DTE Becomes the Majority of SPX Trading | [`notebooks/chapters/ch12_0dte_volume_majority_of_spx.ipynb`](notebooks/chapters/ch12_0dte_volume_majority_of_spx.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch12_0dte_volume_majority_of_spx.ipynb) |
| Chapter 13 — More Underlyings with Daily Expirations | [`notebooks/chapters/ch13_more_underlyings_daily_expirations.ipynb`](notebooks/chapters/ch13_more_underlyings_daily_expirations.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch13_more_underlyings_daily_expirations.ipynb) |
| Chapter 14 — VIX1D: A One-Day Volatility Index | [`notebooks/chapters/ch14_vix1d_one_day_volatility_index.ipynb`](notebooks/chapters/ch14_vix1d_one_day_volatility_index.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch14_vix1d_one_day_volatility_index.ipynb) |
| Chapter 15 — XSP and the Smaller S&P 500 Contracts | [`notebooks/chapters/ch15_xsp_and_smaller_spx_contracts.ipynb`](notebooks/chapters/ch15_xsp_and_smaller_spx_contracts.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch15_xsp_and_smaller_spx_contracts.ipynb) |
| Chapter 16 — Trading Hours: Closer to 24 Hours a Day, Five Days a Week | [`notebooks/chapters/ch16_near_24x5_trading_hours.ipynb`](notebooks/chapters/ch16_near_24x5_trading_hours.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch16_near_24x5_trading_hours.ipynb) |
| Chapter 17 — The Pattern Day Trader Rule Is Gone | [`notebooks/chapters/ch17_end_of_pattern_day_trader_rule.ipynb`](notebooks/chapters/ch17_end_of_pattern_day_trader_rule.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch17_end_of_pattern_day_trader_rule.ipynb) |
| Chapter 18 — Broker Changes | [`notebooks/chapters/ch18_broker_changes.ipynb`](notebooks/chapters/ch18_broker_changes.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch18_broker_changes.ipynb) |
| Chapter 19 — Stress Test: Monday, August 5, 2024 | [`notebooks/chapters/ch19_stress_test_aug_5_2024.ipynb`](notebooks/chapters/ch19_stress_test_aug_5_2024.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch19_stress_test_aug_5_2024.ipynb) |
| Chapter 20 — Did 0DTE Options Make Markets More Fragile? | [`notebooks/chapters/ch20_did_0dte_make_markets_fragile.ipynb`](notebooks/chapters/ch20_did_0dte_make_markets_fragile.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch20_did_0dte_make_markets_fragile.ipynb) |
| Chapter 21 — Bull-Market Regime Bias in 0DTE Short-Premium Win Rates | [`notebooks/chapters/ch21_bull_regime_bias_0dte_win_rates.ipynb`](notebooks/chapters/ch21_bull_regime_bias_0dte_win_rates.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch21_bull_regime_bias_0dte_win_rates.ipynb) |
| Chapter 22 — Presidential Statements, Overnight Gaps and Intraday Swings, 2018–2026 | [`notebooks/chapters/ch22_presidential_statements_gaps_swings.ipynb`](notebooks/chapters/ch22_presidential_statements_gaps_swings.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch22_presidential_statements_gaps_swings.ipynb) |
| Chapter 23 — Mag 7 Concentration, SPY/SPX Beta, and Strike Selection | [`notebooks/chapters/ch23_mag7_concentration_beta_strikes.ipynb`](notebooks/chapters/ch23_mag7_concentration_beta_strikes.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch23_mag7_concentration_beta_strikes.ipynb) |
| Chapter 16 · Example 1 — From a prompt to an SPXW 0DTE chain, deltas and an IV smile | [`notebooks/chapters/ch24_ex1_spxw_chain_delta_iv.ipynb`](notebooks/chapters/ch24_ex1_spxw_chain_delta_iv.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch24_ex1_spxw_chain_delta_iv.ipynb) |
| Chapter 16 · Example 2 — An AI-built iron condor, sent only to the PAPER account | [`notebooks/chapters/ch24_ex2_paper_iron_condor.ipynb`](notebooks/chapters/ch24_ex2_paper_iron_condor.ipynb) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/histidineARG/0dte-handbook-companion/blob/main/notebooks/chapters/ch24_ex2_paper_iron_condor.ipynb) |

## Start offline

Begin with [Common combos, P/L and order objects](notebooks/strategies/00_common_combos_payoff_orders.ipynb). It covers covered calls, short puts, iron condors and iron butterflies, their signed legs, expiry P/L, break-even points and risk bounds. The order-object exercises use `ib_async` for single-leg and BAG combinations, buy/write, take-profit, stop, bracket/OCA, modification and cancellation representations. They do not connect, request quotes or send orders.

Use Python 3.12 for this reviewed release and its pinned dependencies. Work in a virtual environment. From the companion directory:

```bash
python3 -m venv ../ed2-reader-venv
# Activate that environment using your operating system's normal command.
python -m pip install -r requirements-tested.txt
python -B tools/validate_offline_release.py --tests
jupyter lab notebooks/strategies/00_common_combos_payoff_orders.ipynb
```

No TWS, broker account, market-data subscription or credentials are needed for this learning path. All inputs are fictional. Payoffs are at expiry, exclude financing/dividends/assignment paths and use the stated cost assumptions; they are not current quotes, margin estimates, fills or forecasts.

## Whole-portfolio sensitivity lab

Open [Portfolio Theta and beta-weighted Delta](notebooks/strategies/01_portfolio_theta_beta_delta.ipynb) after the combo lab. It uses eleven synthetic rows covering shares, a short call, short puts, an iron condor and an iron butterfly. It reports signed per-leg and per-strategy exposure, SPY-equivalent Delta, local P/L for SPY ±1%, and signed calendar-model-day Theta. All prices, betas, Greeks and NAV are invented; no account is read. Missing inputs and mixed Theta conventions are rejected. This is a frozen-input sensitivity calculation, not nonlinear repricing or a forecast.

## Read-only TWS / IB Gateway (optional)

Follow the [TWS, Gateway and optional IBC setup guide](docs/TWS_GATEWAY_IBC_SETUP.md), then open [Notebook 02](notebooks/connectivity/02_readonly_tws_quotes_greeks.ipynb). It defaults to a synthetic schema example. Connecting requires explicit Paper and broker Read-Only confirmations; it observes SPY and at most four qualified options, recording data type, quotes, raw model Greeks and UTC callback receipt times. No positions, account values, orders, executions or what-if requests are fetched. The helper blocks outbound requests outside a narrow quote allowlist and cancels only its own data subscriptions. It never sends an order.

Read the [implementation and evidence limits](docs/READ_ONLY_TWS.md). Offline/mocked tests are separate from the [limited Paper connection check](docs/READ_ONLY_ACCEPTANCE.md): delayed model fields were observed, but independent quotes and the full automatic notebook path remain unverified. Data may be delayed, frozen, missing or of unknown type. IBC is optional and its original upstream is retired/archived; manual startup remains sufficient. No unattended service or credential-bearing configuration is supplied.

## Chapter 15-16 scripts (Paper only, offline by default)

The [chapter scripts guide](docs/CHAPTER_SCRIPTS.md) maps each file the book cites. Everything starts as an offline, synthetic demo:

```bash
python scripts/ch15/run_order_demos.py            # builds orders, sends nothing
python scripts/ch15/check_connection.py --demo    # synthetic connection report
python scripts/ch16/preclose_risk_check.py --demo # synthetic pre-close alerts (alerts only)
```

Notebooks: [Chapter 16 example 1](notebooks/chapters/ch24_ex1_spxw_chain_delta_iv.ipynb) (chain, delta, IV) and [example 2](notebooks/chapters/ch24_ex2_paper_iron_condor.ipynb) (iron condor, dry run by default). Connecting needs an explicit flag and your paper account code in `EXPECTED_PAPER_ACCOUNT`; orders also need the typed phrase `SEND TO PAPER`. Paper only; never a live account.

## Research archive (chapter notebooks and figure scripts)

The Second Edition cites archived research references. They are here as sanitized copies: [20 chapter notebooks](notebooks/chapters) (old numbering in the file names) and the [figure scripts](figures/scripts), including `fig4-09_spx_0dte_volume_cboe.py`, which draws Cboe's published SPX 0DTE volume figures offline from a committed CSV. Most scripts download public Yahoo Finance and Cboe history and need network access; install the optional dependencies with `pip install -r requirements-tested.txt -r requirements-research.txt`. A few sections were first built from end-of-day option-chain files that are not distributed: they print `SKIPPED: requires your own data` and each has a public Black-Scholes `*_model` counterpart. [docs/RESEARCH_ARCHIVE.md](docs/RESEARCH_ARCHIVE.md) lists every file, its data source and whether it runs. These are research code, not trading tools: they place no orders and never connect to a broker.

## Release scope and notices

Read the [common-combo guide](docs/COMMON_COMBOS.md), [third-party notices](THIRD_PARTY_NOTICES.md), and [safe issue-reporting notes](SECURITY.md). The candidate version is recorded in VERSION; the manifest identifies the source commit and hashes of distributed files. The payoff module distributed here contains only the pure functions used by these offline lessons. The repository starts with a sanitized export; private development history is excluded, and the account/order helpers are limited to the paper-only chapter scripts described in the chapter-scripts guide.

## How it connects to the book

- Chapters 4 and 6: option mechanics, covered calls and stock exposure.
- Chapter 7: iron butterfly and iron condor structures, expected P/L versus win rate.
- Chapter 8: risk units and limits of payoff/Greek approximations.
- Chapters 15–16: distinguish an offline order object from broker authorization, acknowledgment and execution.
- Chapter 17 and Appendix C: classify evidence as offline, read-only, paper execution or not tested.

Preview 0.1.0-rc8 contains the two offline labs, the explicitly enabled read-only Paper market-data notebook, setup guides and a credential-free IBC teaching template. Added in rc6 for Chapters 15 and 16 (see [chapter scripts](docs/CHAPTER_SCRIPTS.md)): the paper-only order-demo and pre-close scripts under `scripts/`, the Chapter 16 notebooks, and the helper modules they import. They run offline by default; any connection or order needs explicit opt-in, a matching `DU`/`DF` Paper account and a typed confirmation. Added in rc7: the [research archive](docs/RESEARCH_ARCHIVE.md) (chapter notebooks and figure scripts built on public data). Added in rc8: the nine [data-package scripts](docs/RESEARCH_ARCHIVE.md#data-package-figuresdata_package) the book cites as `scripts/01_download.py` to `08_spy_metrics.py` (now `figures/data_package/scripts/`), and the scripts for the diagrams of Chapters 14 to 18 and for Figures 6-9, 6-8 and 7-1 as printed. The old order scripts, historical order demonstrations, private research data and unattended IBC launch scripts remain outside this package.

## Downloads and versions

Source: [GitHub companion repository](https://github.com/histidineARG/0dte-handbook-companion). Download the versioned ZIP and SHA-256 checksum from [Releases](https://github.com/histidineARG/0dte-handbook-companion/releases). Select the version matched to the book and retain it when reproducing a result. Preview versions may change before the book is finalized. Report reproducible issues using synthetic inputs.

## License and boundaries

The included code uses the repository's [MIT license](LICENSE). The book text and cover are separate copyrighted works and are not included in the code download. Third-party datasets retain their own terms. Do not submit account information, credentials, private trading parameters or licensed option-chain exports in issues.

Educational use only. No investment advice, execution service, live-activation tutorial or performance guarantee is provided. Orders shown in the offline labs are unresolved teaching objects with transmit disabled. The Chapter 15-16 scripts can place Paper orders only after explicit opt-in, a matching `DU`/`DF` account and a typed confirmation; never use them with a live account.

`transmit=False` does not prevent an API request: passing an order to `placeOrder` can still create a held order in TWS. These objects must never be sent. The buy/write numeric limit is a non-economic placeholder; stock-option BAG price units are not verified by this lesson.

## Pristine export versus a working copy

The validator checks the exact manifest and rejects extra files, including caches, bytecode and OS metadata. Keep the environment outside the export and run validation before modifying Notebooks or generating output. For editable package installation or CSV/plot regeneration, make a separate working copy, then install with `python -m pip install -c requirements-tested.txt -e '.[dev,notebooks]'`. Run `python -m handbook_ibkr.strategy_lab --out output/strategy-lab` or `python examples/plot_strategy_lab.py` there. A working copy is not a release archive. Never distribute a directory recursively; use only the reviewed allowlisted ZIP.
