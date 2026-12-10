# Chapter scripts, notebooks and helpers (Chapters 15 and 16)

Everything here is **PAPER ONLY** and **offline by default**. Educational use only; not investment
advice. Every threshold, strike distance and quantity is an illustrative example.

Runnable scripts live in `scripts/`; import-only library code lives in `src/handbook_ibkr/`.

## Safety model

* Offline first. Each script and notebook runs a synthetic demo (`handbook_ibkr.demo.DemoIB`, placeholder
  account `DUSYNTH01`) unless you opt in to a connection.
* The paper guard (`handbook_ibkr.paper_guard`) refuses unless **all** of these hold: the host is
  loopback; every managed account starts with `DU` or `DF`; one of them equals the account you named in
  the environment variable `EXPECTED_PAPER_ACCOUNT`; you opted in explicitly (a `--connect-paper` or
  `--execute-paper` flag, or `ALLOW_PAPER_CONNECTION = True` in a notebook).
* Sending needs one more step: the typed phrase `SEND TO PAPER`, which returns a `SendPermit` bound to
  that session and account. Every helper that calls `placeOrder` requires that permit.
* Orders are built with `transmit=False` and are priced to rest. No script flattens, closes or
  market-orders anything; each cancels only orders it placed itself (identified by `orderRef`).
* Account codes are printed masked (`DU****`). Keep your account code in the environment, not in files.
* The guard is a protection against accidents, not a security boundary. Also keep TWS's own
  "Read-Only API" setting on for everything except a deliberate paper order test, and never point any
  of this at a live account.

## Map: manuscript reference to file

| Manuscript reference | File in this repository | Notes |
|---|---|---|
| Ch15 `ch15/paper_guard.py` | `src/handbook_ibkr/paper_guard.py` | Import it: `from handbook_ibkr.paper_guard import ...` |
| Ch15 `ch15/snippets/place_limit.py` | `scripts/ch15/snippets/place_limit.py` | Needs a permit; builds held by default |
| Ch15 `ch15/snippets/modify_limit.py` | `scripts/ch15/snippets/modify_limit.py` | Same order id, new price |
| Ch15 `ch15/snippets/cancel_order.py` | `scripts/ch15/snippets/cancel_order.py` | Cancel waits for the broker's answer |
| Ch15 `ch15/snippets/bracket_take_profit.py` | `scripts/ch15/snippets/bracket_take_profit.py` | Transmit chain parent False, take-profit False, stop True |
| Ch15 `ch15/snippets/attach_take_profit.py` | `scripts/ch15/snippets/attach_take_profit.py` | Held (`transmit=False`) unless you ask otherwise and hold a permit |
| Ch15 `ch15/snippets/delayed_quote.py` | `scripts/ch15/snippets/delayed_quote.py` | Read-only quote |
| Ch15 `ch15/run_order_demos.py` | `scripts/ch15/run_order_demos.py` | Offline build by default; `--execute-paper` opt-in |
| Ch15 read-only check (Listings 15-3, 15-4) | `scripts/ch15/check_connection.py` | `--demo` default; `--connect-paper` read-only |
| Ch16 `scripts/ch24/preclose_risk_check.py` (old path) | `scripts/ch16/preclose_risk_check.py` | Alerts only; exit codes 0/1/2/3 |
| Ch16 `scripts/cron/crontab.example` | `scripts/cron/crontab.example` | Pre-close check only |
| Ch16 Example 1 notebook (`notebooks/ch24/...`, old path) | `notebooks/chapters/ch24_ex1_spxw_chain_delta_iv.ipynb` | Offline demo by default |
| Ch16 Example 2 notebook (`notebooks/ch24/...`, old path) | `notebooks/chapters/ch24_ex2_paper_iron_condor.ipynb` | `DRY_RUN = True`; send cell needs a permit |
| Ch16 `src/handbook_ibkr/ai_tws.py` | `src/handbook_ibkr/ai_tws.py` | Chain rows, delta picker, condor risk, alerts |
| Ch16 `src/handbook_ibkr/clock.py` | `src/handbook_ibkr/clock.py` | Rule-based NYSE calendar 2023-2035 |
| Listings 16-3, 16-6 (`marketdata`, `orders`) | `src/handbook_ibkr/marketdata.py`, `orders.py` | `orders.whatif` needs a `PaperSession` |
| Ch16 `tools/build_ch24_notebooks.py` | `tools/build_ch24_notebooks.py` | Regenerates the two notebooks |
| Ch16 `tests/test_ch24_ai_tws.py` | `tests/test_ai_tws.py`, `tests/test_clock.py`, `tests/test_paper_guard.py`, `tests/test_chapter_scripts.py` | Offline, network blocked |

Archived research references (no brokerage code; see [RESEARCH_ARCHIVE.md](RESEARCH_ARCHIVE.md)):

| Manuscript reference | File in this repository |
|---|---|
| `figures/scripts/fig4-09_spx_0dte_volume_cboe.py` (Ch4) | `figures/scripts/fig4-09_spx_0dte_volume_cboe.py` (offline) |
| `figures/scripts/fig6-08_daily_covered_call_model.py` (Ch6) | same path (network) |
| `figures/scripts/fig6-08_daily_covered_call_model_book.py`, `fig6-09_0dte_1dte_comparison.py` (Figures 6-8 and 6-9) | same paths (network); the model of Figure 6-9 is `figures/scripts/covered_call_compare.py` |
| `figures/scripts/fig7-02_fly_vs_condor_payoff_book.py` (Figure 7-1, print layout) | same path (offline) |
| `scripts/01_download.py` to `scripts/08_spy_metrics.py` "of the data package" (Chapters 1, 2, 5, 7, 9, 12) | `figures/data_package/scripts/01_download.py` to `08_spy_metrics.py` (01 and 07 need the network; see [the package README](../figures/data_package/README.md)) |
| Figures 14-1, 14-2, 15-1, 15-6, 15-A, 16-1, 16-B, 16-C, 17-1, 18-1, 18-2 (diagrams) | `figures/scripts/fig14-01_teaching_architecture.py`, `fig14-02_validation_stages.py`, `fig15-01_paper_architecture.py`, `fig15-06_offline_condor_preview.py`, `fig15-a_readonly_network.py`, `fig16-01_paper_confirmation.py`, `fig16-b_synthetic_readonly.py`, `fig16-c_synthetic_stock_preview.py`, `fig17-01_guardrail_layers.py`, `fig18-01_teaching_day.py`, `fig18-02_synthetic_dashboard.py` (all offline; the diagrams hold invented values only) |
| `figures/scripts/model_options.py` (Ch11-13) | same path |
| `figures/scripts/public_equity.py` (Ch12-13) | same path |
| `figures/data/public/presidential_events.csv` (Ch12) | same path |
| `notebooks/chapters/ch01_...` to `ch07_...`, `ch11_...`, `ch19_...`, `ch21_...` to `ch23_...` | same paths; Ch9's "ch12_... to ch18_..." and Ch10's `ch20_...` are included too |

The file names `ch24_ex1_...` and `ch24_ex2_...` and the generator `tools/build_ch24_notebooks.py` keep
`ch24` because the manuscript cites them that way, although the content belongs to Chapter 16. The
separate folders `notebooks/ch24/` and `scripts/ch24/` are gone: the two notebooks sit in
`notebooks/chapters/` with the other chapter notebooks, and the pre-close script sits in `scripts/ch16/`,
next to `scripts/ch15/`.

## Chapter 16 examples: from research to paper trading

Companion code for Chapter 16 of *The 0DTE Options Handbook*, Second Edition. An AI assistant writes the
code; the trader reviews it, runs it on a **paper** account, and places every trade.

| File | Example |
|---|---|
| [ch24_ex1_spxw_chain_delta_iv.ipynb](../notebooks/chapters/ch24_ex1_spxw_chain_delta_iv.ipynb) | 1. Read-only: SPXW 0DTE chain, IB model delta and IV, smile and a small surface |
| [ch24_ex2_paper_iron_condor.ipynb](../notebooks/chapters/ch24_ex2_paper_iron_condor.ipynb) | 2. Iron condor as one BAG combo, whatIf, dry-run by default, typed confirmation, paper only, read back fills |
| [`scripts/ch16/preclose_risk_check.py`](../scripts/ch16/preclose_risk_check.py) | 3. Pre-close risk check for cron/systemd: alerts only, never closes anything |

Shared helpers: [`src/handbook_ibkr/ai_tws.py`](../src/handbook_ibkr/ai_tws.py) (typed confirmation,
ET expiry, SPXW contract checks, delta strike picker, condor risk, pre-close alerts) and
[`src/handbook_ibkr/paper_guard.py`](../src/handbook_ibkr/paper_guard.py) (paper-only account gate).
Tests: `tests/test_ai_tws.py`, `tests/test_paper_guard.py` (offline).

Both notebooks run the **offline demo** by default; every number is synthetic. They connect only when
you set `ALLOW_PAPER_CONNECTION = True` and name your paper account in the
`EXPECTED_PAPER_ACCOUNT` environment variable. Regenerate them with
`python tools/build_ch24_notebooks.py`; they are committed without outputs. The offline validator
executes these two notebooks (and the older strategy and connectivity notebooks); the archived research
notebooks in the same folder are only syntax-checked, because they need pandas and network access.

## Running

```bash
python scripts/ch15/run_order_demos.py                  # offline: builds orders, sends nothing
python scripts/ch15/check_connection.py --demo          # offline: synthetic output
python scripts/ch16/preclose_risk_check.py --demo       # offline: synthetic alerts, exit code 2

export EXPECTED_PAPER_ACCOUNT=<your paper account code>   # only for the opt-in modes below
python scripts/ch15/check_connection.py --connect-paper   # read-only
python scripts/ch15/run_order_demos.py --execute-paper    # paper orders; typed confirmation
```

`--execute-paper` places one resting order, changes its price, cancels it, builds a bracket and cancels
it. If a fill happens anyway, close the position yourself in TWS.

## What is deliberately not here

* Real transcripts and screenshots of a paper session (`ch15/demo_output/console.txt`,
  `ch15/screenshots/`), the stored-output order notebook (`ch15/order_demos.ipynb`) and the old
  subscription notes: they cannot be verified free of account details.
* The old scripts that sent orders by default, flattened positions or connected unconditionally.
* Private option data. The chapter-by-chapter research archive (`notebooks/chapters/`, `figures/scripts/`)
  is now included as sanitized public-data copies; see [RESEARCH_ARCHIVE.md](RESEARCH_ARCHIVE.md).
* Unattended IBC and systemd launch units.
* The scripts and screenshots behind Figures 15-4, 15-8 to 15-10, 16-2 and 16-D to 16-G. They show output of real paper sessions and delayed broker market data; the book prints them as images only. The diagram-only figures of Chapters 14 to 18 are included (see the map above), and [RESEARCH_ARCHIVE.md](RESEARCH_ARCHIVE.md#not-included) lists every exclusion.
