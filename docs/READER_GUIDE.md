# The 0DTE Options Handbook — free companion code

Companion to the Second Edition by Bill Cui, PhD: *Strategies, Risk Management, and AI-Assisted Workflows*.

Book website: [0dteoption.com](https://0dteoption.com/) · [Reader resources](https://0dteoption.com/resources/)

Free companion code for the Second Edition. This is a public preview release while the book undergoes final author review. The book is sold separately; no purchase, receipt, email signup or GitHub account is required to download this code.

## Start offline

Begin with [Common combos, P/L and order objects](../notebooks/strategies/00_common_combos_payoff_orders.ipynb). It covers covered calls, short puts, iron condors and iron butterflies, their signed legs, expiry P/L, break-even points and risk bounds. The order-object exercises use `ib_async` for single-leg and BAG combinations, buy/write, take-profit, stop, bracket/OCA, modification and cancellation representations. They do not connect, request quotes or send orders.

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

Open [Portfolio Theta and beta-weighted Delta](../notebooks/strategies/01_portfolio_theta_beta_delta.ipynb) after the combo lab. It uses eleven synthetic rows covering shares, a short call, short puts, an iron condor and an iron butterfly. It reports signed per-leg and per-strategy exposure, SPY-equivalent Delta, local P/L for SPY ±1%, and signed calendar-model-day Theta. All prices, betas, Greeks and NAV are invented; no account is read. Missing inputs and mixed Theta conventions are rejected. This is a frozen-input sensitivity calculation, not nonlinear repricing or a forecast.

## Release scope and notices

Read the [common-combo guide](COMMON_COMBOS.md), [third-party notices](../THIRD_PARTY_NOTICES.md), and [safe issue-reporting notes](../SECURITY.md). The candidate version is recorded in VERSION; the manifest identifies the source commit and hashes of distributed files. The payoff module distributed here contains only the pure functions used by these offline lessons. The repository starts with a sanitized export; private development history and connected account/order helpers are excluded.

## How it connects to the book

- Chapters 4 and 6: option mechanics, covered calls and stock exposure.
- Chapter 7: iron butterfly and iron condor structures, expected P/L versus win rate.
- Chapter 8: risk units and limits of payoff/Greek approximations.
- Chapters 15–16: distinguish an offline order object from broker authorization, acknowledgment and execution.
- Chapter 17 and Appendix C: classify evidence as offline, read-only, paper execution or not tested.

The initial downloadable candidate contains only the offline labs. Older chapter-number aliases, connected strategy notebooks, CLI execution paths, IBC templates and historical order demonstrations remain outside that candidate pending separate review. This does not remove them from the private development archive or certify them for public use.

## Downloads and versions

Source: [GitHub companion repository](https://github.com/histidineARG/0dte-handbook-companion). Download the versioned ZIP and SHA-256 checksum from [Releases](https://github.com/histidineARG/0dte-handbook-companion/releases). Select the version matched to the book and retain it when reproducing a result. Preview versions may change before the book is finalized. Report reproducible issues using synthetic inputs.

## License and boundaries

The included code uses the repository's [MIT license](../LICENSE). The book text and cover are separate copyrighted works and are not included in the code download. Third-party datasets retain their own terms. Do not submit account information, credentials, private trading parameters or licensed option-chain exports in issues.

Educational use only. No investment advice, execution service, live-activation tutorial or performance guarantee is provided. Orders shown in the lab are unresolved teaching objects with transmit disabled.

`transmit=False` does not prevent an API request: passing an order to `placeOrder` can still create a held order in TWS. These objects must never be sent. The buy/write numeric limit is a non-economic placeholder; stock-option BAG price units are not verified by this lesson.

## Pristine export versus a working copy

The validator checks the exact manifest and rejects extra files, including caches, bytecode and OS metadata. Keep the environment outside the export and run validation before modifying Notebooks or generating output. For editable package installation or CSV/plot regeneration, make a separate working copy, then install with `python -m pip install -c requirements-tested.txt -e '.[dev,notebooks]'`. Run `python -m handbook_ibkr.strategy_lab --out output/strategy-lab` or `python examples/plot_strategy_lab.py` there. A working copy is not a release archive. Never distribute a directory recursively; use only the reviewed allowlisted ZIP.
