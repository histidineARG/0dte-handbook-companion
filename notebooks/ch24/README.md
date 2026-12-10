# Chapter 16 examples — AI assistants meet TWS: from research to paper trading

Companion code for Chapter 16 of *The 0DTE Options Handbook*, Second Edition (the folder keeps the
name `ch24`, which the manuscript cites). An AI assistant writes the code; the trader reviews it, runs
it on a **paper** account, and places every trade.

| File | Example |
|---|---|
| [ch24_ex1_spxw_chain_delta_iv.ipynb](ch24_ex1_spxw_chain_delta_iv.ipynb) | 1. Read-only: SPXW 0DTE chain, IB model delta and IV, smile and a small surface |
| [ch24_ex2_paper_iron_condor.ipynb](ch24_ex2_paper_iron_condor.ipynb) | 2. Iron condor as one BAG combo, whatIf, dry-run by default, typed confirmation, paper only, read back fills |
| [`scripts/ch24/preclose_risk_check.py`](../../scripts/ch24/preclose_risk_check.py) | 3. Pre-close risk check for cron/systemd: alerts only, never closes anything |

Shared helpers: [`src/handbook_ibkr/ai_tws.py`](../../src/handbook_ibkr/ai_tws.py) (typed confirmation,
ET expiry, SPXW contract checks, delta strike picker, condor risk, pre-close alerts) and
[`src/handbook_ibkr/paper_guard.py`](../../src/handbook_ibkr/paper_guard.py) (paper-only account gate).
Tests: `tests/test_ai_tws.py`, `tests/test_paper_guard.py` (offline).

Both notebooks run the **offline demo** by default; every number is synthetic. They connect only when
you set `ALLOW_PAPER_CONNECTION = True` and name your paper account in the
`EXPECTED_PAPER_ACCOUNT` environment variable. Regenerate them with
`python tools/build_ch24_notebooks.py`; they are committed without outputs.

*Educational use only. Not investment advice. All parameters are illustrative examples.*
