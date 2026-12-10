# Public preview 0.1.0-rc8

Closes the gaps found when every code, chart and notebook reference of the Second Edition was checked against this repository.

* **Data package.** Adds the nine scripts the book cites as `scripts/01_download.py` to `scripts/08_spy_metrics.py` ("the data package") as `figures/data_package/scripts/` (`01_download`, `02_ch5_stats`, `03_vrp`, `04_structures_kelly`, `04b_sensitivity`, `05_charts`, `06_worked_examples`, `07_beta_table`, `08_spy_metrics`, plus `pipeline_common.py`), with a README. Every path is relative; downloads go to `figures/data/cache/data_package/` and results to `figures/out/data_package/` (both git-ignored). The charts they write were byte-identical to the book's files and the Chapter 7 results matched exactly when checked against a fresh download; results that use Yahoo's adjusted close agree to about 7 digits (Yahoo restates adjusted history). `09_build_docx.py` is not included.
* **Figure scripts.** Adds scripts for the diagrams and figures that had none: Figures 14-1, 14-2, 15-1, 15-6, 15-A, 16-1, 16-B, 16-C, 17-1, 18-1 and 18-2 (offline, invented values only), Figure 6-9 (`fig6-09_0dte_1dte_comparison.py` with the model in `covered_call_compare.py`), and the printed versions of Figures 6-8 and 7-1 (`fig6-08_daily_covered_call_model_book.py`, `fig7-02_fly_vs_condor_payoff_book.py`). With the matplotlib version that drew each book image they reproduce it pixel for pixel. Adds `figures/data/public/fig15-06_condor_inputs.json` (invented legs).
* **Not included**, and now documented in `docs/RESEARCH_ARCHIVE.md` and `docs/CHAPTER_SCRIPTS.md`: the figures and screenshots built from real paper-session output and delayed broker data (15-4, 15-8 to 15-10, 16-2, 16-D to 16-G), real session notebooks, and unattended launch templates.
* Adds `tests/test_data_package_and_diagrams.py` (offline, sockets blocked): runs the data-package scripts on synthetic prices, renders every diagram script and unit-tests the covered-call model against an independent implementation of the first version's rules.
* Includes the folder fold below (the two Chapter 16 example notebooks move into `notebooks/chapters/`, `scripts/ch24/` becomes `scripts/ch16/`). No broker code was added or changed.

Moves the two Chapter 16 example notebooks from `notebooks/ch24/` into `notebooks/chapters/` (file names
`ch24_ex1_spxw_chain_delta_iv.ipynb` and `ch24_ex2_paper_iron_condor.ipynb` kept), folds the old
`notebooks/ch24/README.md` into `docs/CHAPTER_SCRIPTS.md` (section "Chapter 16 examples"), and renames
`scripts/ch24/` to `scripts/ch16/`, next to `scripts/ch15/`. All references in the docs, the cron example,
the tests and the notebook generator follow. The offline validator now decides by file name: it executes
the two `ch24_ex*` notebooks and syntax-checks the archived research notebooks in the same folder. No
code behaviour changed.

# Public preview 0.1.0-rc7

Adds sanitized copies of the archived research references the Second Edition cites: all 20 chapter notebooks under `notebooks/chapters/` (outputs cleared; claim-audit tables, draft links and review notes removed) and 82 figure scripts plus 5 helper modules under `figures/scripts/` (`common.py`, `book.py`, `public_equity.py`, `model_options.py`, `own_chains.py`), with the public CSV files they read in `figures/data/public/`. `fig4-09_spx_0dte_volume_cboe.py` runs offline from `cboe_spx_0dte_volume.csv`; most other scripts download public Yahoo Finance and Cboe history. Sections that were built from end-of-day option-chain files stay marked "requires your own data" (they print `SKIPPED` and each has a public model counterpart); the two figure scripts that read non-distributable files directly are left out. Adds `requirements-research.txt` and a `research` extra, `docs/RESEARCH_ARCHIVE.md`, hygiene and import tests (offline), and teaches the validator to syntax-check, not execute, the archive notebooks. No broker code was added or changed. See [docs/RESEARCH_ARCHIVE.md](docs/RESEARCH_ARCHIVE.md).

# Public preview 0.1.0-rc6

Adds the Chapter 15 and 16 companion code the Second Edition cites: `scripts/ch15/` (read-only connection
check, order-demo script and snippets), `scripts/ch24/preclose_risk_check.py` and `scripts/cron/crontab.example`,
`notebooks/ch24/` (two examples that run an offline synthetic demo by default), and the modules
`paper_guard`, `ai_tws`, `clock`, `orders`, `marketdata`, `contracts`, `pricing`, `greeks`, `demo` and
`nb_support` under `src/handbook_ibkr/`. Every connection and every order needs explicit opt-in, a `DU`/`DF`
Paper account that matches `EXPECTED_PAPER_ACCOUNT`, loopback host and a typed confirmation; orders default
to `transmit=False`; no script flattens or closes positions. The market calendar is rule-based (no
`pandas_market_calendars`). Offline tests run with the network blocked. `docs/CHAPTER_SCRIPTS.md` maps manuscript
references to files. Also removes a machine name from two older documentation lines. See
[docs/CHAPTER_SCRIPTS.md](docs/CHAPTER_SCRIPTS.md).

# Public preview 0.1.0-rc5

Fixes callback recording discovered during the limited Paper acceptance run: ib_async 2.2.0 caches its price fast-path and some decoder callbacks before the helper wraps them. Rebind the decoder/client callbacks before connecting, and test actual decoded messages and the cached price path. RC4 could fail to record prices/data type and stop option selection despite a successful connection. No order-related functionality was added. RC4 is superseded for connected queries; the offline labs are unchanged.

# Public preview 0.1.0-rc4

Adds opt-in read-only Paper TWS/IB Gateway connection, SPY quotes, a bounded option sample and raw model Greeks. Defaults remain offline; no account/position/order/execution/what-if requests. Tested serialization allowlist, startup privacy, callback evidence, timeout/cancellation cleanup and credential-free IBC template. Adds manual setup guides and optional IBC guidance with upstream retirement status. Offline/mocked validation is not a fresh broker-connected or IBC-startup certification. Existing payoff calculations are unchanged.

# Public preview 0.1.0-rc3

Initial public companion release, authorized by the author. Based on reviewed and corrected RC2: 33 passing tests and two offline notebooks. RC3 changes release metadata and reader links only; the calculations and order-object lessons are unchanged. Quant independently reviewed RC1; independent RC3 review is not claimed.

# Release candidate 0.1.0-rc2

Historical private review candidate. Addresses Quant RC1 findings: standalone Notebook startup, editable leg quantity/sign/price handling, consistent Python 3.12 constraints, CSV line endings, input validation, manifest/stray-file checks and isolated Notebook kernels. RC1 remains preserved as the reviewed snapshot. The stock-option BAG price remains an explicitly unverified non-economic placeholder. 

# Release candidate 0.1.0-rc1

Private review candidate; not yet published. Includes four synthetic option/stock payoff examples, unresolved ib_async order objects, and a synthetic portfolio Theta/beta-weighted Delta lesson. Reader links and package boundaries reviewed. Connected code, research datasets, manuscript, credentials and historical Git history are excluded. Validation does not establish trading suitability or broker support.
