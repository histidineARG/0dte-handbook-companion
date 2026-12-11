<p align="center"><img src="docs/assets/book-cover-ed2.jpg" alt="The 0DTE Options Handbook, Second Edition, by Bill Cui, PhD" width="320"></p>

# The 0DTE Options Handbook — free companion code

Companion to the Second Edition by Bill Cui, PhD: *Strategies, Risk Management, and AI-Assisted Workflows*.

**The book is available now on Amazon Kindle: [The 0DTE Options Handbook: Strategies, Risk Management, and AI-Assisted Workflows](https://www.amazon.com/dp/B0HVMXMPZM).**

**The paperback is available now on Amazon: [Paperback edition](https://www.amazon.com/dp/B0HVMRJQVH).**

Book website: [0dteoption.com](https://0dteoption.com/) · [Reader resources](https://0dteoption.com/resources/)

Free companion code for the Second Edition. This is a public preview release of the code. The book is sold separately ([Kindle edition on Amazon](https://www.amazon.com/dp/B0HVMXMPZM)); no purchase, receipt, email signup or GitHub account is required to download this code.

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
