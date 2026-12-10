"""Generate notebooks/ch24/*.ipynb (the book's Chapter 16 examples) with empty outputs.

    python tools/build_ch24_notebooks.py

Edit the cells here, regenerate, commit. The folder keeps the name ch24 because the Second Edition
manuscript cites ``notebooks/ch24/...``. Requires nbformat (installed with JupyterLab).
"""

from __future__ import annotations

from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "notebooks" / "ch24"

SETUP = """\
# Setup: works from notebooks/ch24/, notebooks/ or the repo root, with or without `pip install -e .`
import sys, pathlib
here = pathlib.Path.cwd()
root = next(p for p in [here, *here.parents] if (p / "pyproject.toml").exists())
sys.path.insert(0, str(root / "src"))

ALLOW_PAPER_CONNECTION = False   # True only for a local PAPER TWS/Gateway; needs the env var below
# export EXPECTED_PAPER_ACCOUNT=<your DU/DF paper account code>   (never write it in a file)
from handbook_ibkr.nb_support import connect_or_demo
session, CONNECTED = connect_or_demo(allow_connection=ALLOW_PAPER_CONNECTION, readonly={readonly})
ib = session.ib
"""

SAFETY = (
    "> **Safety:** this notebook runs the **offline demo** by default, where every number is "
    "**synthetic**. It connects only if you set `ALLOW_PAPER_CONNECTION = True` *and* name your paper "
    "account in the `EXPECTED_PAPER_ACCOUNT` environment variable; it then refuses any session "
    "whose managed accounts are not all paper (`DU...` or `DF...`) or do not include that account. TWS "
    "paper and live can listen on the same port (7497 is only IB's default for paper), so the account "
    "check, not the port, decides."
)

FOOTER = (
    "*Educational use only. Not investment advice. All parameters are illustrative examples, not the "
    "author's settings. Chapter text: The 0DTE Options Handbook, 2nd edition, Chapter 16.*"
)


def _stable_ids(cells, prefix):
    for i, c in enumerate(cells):
        c["id"] = f"{prefix[:40]}-{i:02d}"
    return cells


def md(s):
    return nbf.v4.new_markdown_cell(s.strip())


def code(s):
    return nbf.v4.new_code_cell(s.strip())


NOTEBOOKS: dict[str, list] = {}

NOTEBOOKS["ch24_ex1_spxw_chain_delta_iv"] = [
    md(f"""
# Chapter 16 · Example 1 — From a prompt to an SPXW 0DTE chain, deltas and an IV smile

The prompt given to the AI assistant (Cursor / Grok Bot) in the chapter:

> *Connect read-only to my paper TWS. Pull today's SPXW 0DTE chain within 3% of the SPX level, show
> bid, ask, mid, IB model delta and implied volatility for calls and puts, plot the IV smile, and
> add the next two expiries as a small surface. Do not place or modify any orders.*

This notebook is the reviewed result. What the human checked before running it:

1. **Read-only session** (`readonly=True`) and a **paper account** check.
2. Contract spec: symbol `SPX`, trading class **`SPXW`**, multiplier 100.
3. The 0DTE expiry is the **New York** date, not the laptop's date.
4. Requests are **batched** (market-data lines, pacing).

{SAFETY}

{FOOTER}"""),
    code(SETUP.format(readonly="True")),
    md("""
## 1. Illustrative parameters
Change these freely; none of them is a trading setting."""),
    code("""
STRIKE_WINDOW_PCT = 0.03   # strikes within +/-3% of the index level (illustrative)
EXTRA_EXPIRIES = 2         # later expiries for the small surface
BATCH = 50                 # contracts per reqTickers call (market-data lines / pacing)
"""),
    md("""
## 2. Index level, chain and today's expiry (ET)
`zero_dte_expiry` refuses a naive timestamp, so the machine's local time zone cannot leak in.
If today's SPXW expiry is not listed (holiday, weekend, demo), the next listed expiry is used and
printed."""),
    code("""
from handbook_ibkr import clock
from handbook_ibkr.ai_tws import zero_dte_expiry, chain_rows
from handbook_ibkr.contracts import spx_index, spxw_chain
from handbook_ibkr.marketdata import index_price

idx = spx_index(); ib.qualifyContracts(idx)
spot = index_price(ib, idx)
chain = spxw_chain(ib, idx)
today = zero_dte_expiry(clock.now_et())
expiries = sorted(e for e in chain.expirations if e >= today)
expiry = expiries[0]
print(f"SPX {spot:.2f} | ET date {today} | expiry used {expiry}" + ("" if expiry == today else "  (NOT 0DTE)"))
strikes = [k for k in chain.strikes if abs(k / spot - 1) <= STRIKE_WINDOW_PCT]
print(f"{len(strikes)} strikes x 2 rights = {2 * len(strikes)} contracts, {-(-2 * len(strikes) // BATCH)} batches")
"""),
    md("""
## 3. Quotes and IB model greeks
Delta and implied volatility come from IB's model greeks (`ticker.modelGreeks`). Without an
options market-data subscription they are missing: the cell counts them instead of guessing."""),
    code("""
rows = chain_rows(ib, expiry, strikes, batch=BATCH)
missing = sum(1 for r in rows if r.delta is None or r.iv is None)
print(f"{len(rows)} rows; {missing} without model greeks" + ("  <- check market data subscription" if missing else ""))
by_strike = {}
for r in rows:
    by_strike.setdefault(r.strike, {})[r.right] = r
def fmt(x, nd=2):
    return "   n/a" if x is None else f"{x:6.{nd}f}"
print("strike   call mid  delta     iv |   put mid  delta     iv")
for k in sorted(by_strike)[:: max(1, len(by_strike) // 12)]:
    c, p = by_strike[k].get("C"), by_strike[k].get("P")
    print(f"{k:6g}  {fmt(c.mid if c else None)} {fmt(c.delta if c else None, 3)} {fmt(c.iv if c else None, 3)} |"
          f"  {fmt(p.mid if p else None)} {fmt(p.delta if p else None, 3)} {fmt(p.iv if p else None, 3)}")
"""),
    md("""
## 4. Check the AI's numbers: recompute delta from IB's IV
A cheap cross-check. Black-Scholes delta from the same IV should sit close to IB's delta; a large gap
means a units, expiry or time-to-expiry mistake somewhere. (In the offline demo the gap is larger:
the demo prices with its own one-day clock.)"""),
    code("""
from handbook_ibkr.greeks import bs
mins = clock.minutes_to_close() if expiry == today else None
t_years = max(mins or 390, 1) / (390 * 252)   # trading-time fraction of a year (approximation)
gaps = sorted(abs(bs(spot, r.strike, t_years, r.iv, r.right).delta - r.delta)
              for r in rows if r.iv and r.delta is not None)
median_gap = gaps[len(gaps) // 2] if gaps else float("nan")
print(f"median |BS delta - IB delta| = {median_gap:.3f}  (expiry {expiry}, t = {t_years * 252:.2f} trading days)")
"""),
    md("""
## 5. IV smile (out-of-the-money side of each right)
The book's version of this plot was captured on a paper account; offline it is synthetic."""),
    code("""
import matplotlib.pyplot as plt
otm = [r for r in rows if r.iv and ((r.right == "P" and r.strike <= spot) or (r.right == "C" and r.strike >= spot))]
fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
for right, name in (("P", "puts"), ("C", "calls")):
    pts = sorted((r.strike, r.iv * 100) for r in otm if r.right == right)
    ax[0].plot([p[0] for p in pts], [p[1] for p in pts], marker=".", label=name)
ax[0].axvline(spot, color="grey", lw=0.8); ax[0].set(xlabel="strike", ylabel="IV, %", title=f"SPXW {expiry} IV smile")
for right in ("C", "P"):
    pts = sorted((r.strike, r.delta) for r in rows if r.right == right and r.delta is not None)
    ax[1].plot([p[0] for p in pts], [p[1] for p in pts], label=right)
ax[1].axvline(spot, color="grey", lw=0.8); ax[1].set(xlabel="strike", ylabel="IB model delta", title="delta by strike")
ax[0].legend(); fig.tight_layout()
if not CONNECTED:
    fig.suptitle("OFFLINE DEMO - synthetic numbers", color="red", y=1.02)
"""),
    md("""
## 6. A small surface: today plus the next expiries
Each expiry is another batch of requests. Keep the window narrow; IB enforces market-data line
limits and request pacing."""),
    code("""
surface = {}
for e in [expiry] + expiries[1:1 + EXTRA_EXPIRIES]:
    for r in (otm if e == expiry else chain_rows(ib, e, strikes, batch=BATCH)):
        if r.iv and ((r.right == "P" and r.strike <= spot) or (r.right == "C" and r.strike >= spot)):
            bucket = round((r.strike / spot - 1) * 100 / 0.5) * 0.5   # moneyness in 0.5% buckets
            surface.setdefault(e, {}).setdefault(bucket, []).append(r.iv * 100)
buckets = sorted({b for v in surface.values() for b in v})[:: 2]
print("expiry   " + " ".join(f"{b:+5.1f}%" for b in buckets))
for e, v in surface.items():
    print(e, " ".join(f"{sum(v[b]) / len(v[b]):6.1f}" if b in v else "   n/a " for b in buckets))
"""),
    md("""
## 7. Disconnect
Nothing in this notebook can send an order: the session was opened read-only."""),
    code("""
ib.disconnect()
"""),
]

NOTEBOOKS["ch24_ex2_paper_iron_condor"] = [
    md(f"""
# Chapter 16 · Example 2 — An AI-built iron condor, sent only to the PAPER account

The prompt given to the AI assistant in the chapter:

> *Build a 1-lot SPXW 0DTE iron condor on my paper account: short strikes nearest 0.10 delta,
> 25-point wings. Price it as one combo at mid, show max loss, breakevens and IB's whatIf margin.
> Default to dry-run. Only send if I type the confirmation, then read back order status and fills.*

The parameters are **illustrative**, chosen to make the mechanics visible, not a strategy.

Four gates stand between this notebook and an order:

1. `DRY_RUN = True` (default),
2. the session's managed accounts must all be paper (`DU` or `DF`) and match the account you named in
   `EXPECTED_PAPER_ACCOUNT`,
3. the new-position time window (ET) must be open,
4. you type the confirmation phrase.

{SAFETY}

{FOOTER}"""),
    code(SETUP.format(readonly="False")),
    code("""
DRY_RUN = True          # set to False only on a connected PAPER session, during market hours
MAX_SPREAD_PCT = 0.15   # illustrative quote-quality limit (spread as a share of mid)
SHORT_DELTA = 0.10      # illustrative
WING_WIDTH = 25         # index points, illustrative
QTY = 1
ORDER_REF = "hb-ch24-ex2"
"""),
    md("""
## 1. Gate: paper account
`require_paper_account` raises unless the account code starts with `DU` or `DF`. Only the first two
letters are ever printed."""),
    code("""
from handbook_ibkr.ai_tws import require_paper_account, masked
ACCOUNT = require_paper_account(session.account)
print("paper account", masked(ACCOUNT), "| connected" if CONNECTED else "| OFFLINE DEMO (synthetic)")
"""),
    md("""
## 2. Today's chain around the money (ET date, SPXW)"""),
    code("""
from handbook_ibkr import clock
from handbook_ibkr.ai_tws import zero_dte_expiry, chain_rows, iron_condor_strikes, condor_risk
from handbook_ibkr.contracts import spx_index, spxw_chain
from handbook_ibkr.marketdata import index_price

idx = spx_index(); ib.qualifyContracts(idx)
spot = index_price(ib, idx)
chain = spxw_chain(ib, idx)
today = zero_dte_expiry(clock.now_et())
expiry = today if today in chain.expirations else sorted(e for e in chain.expirations if e >= today)[0]
window = [k for k in chain.strikes if abs(k / spot - 1) <= 0.03]
rows = chain_rows(ib, expiry, window)
s = iron_condor_strikes(rows, chain.strikes, SHORT_DELTA, WING_WIDTH)
print(f"SPX {spot:.2f}  expiry {expiry}{'' if expiry == today else ' (NOT 0DTE)'}")
print(f"long {s.long_put:g}P / short {s.short_put:g}P / short {s.short_call:g}C / long {s.long_call:g}C")
"""),
    md("""
## 3. One combo (BAG), priced at mid
IB's convention: a credit combo is a **BUY** of the BAG at a **negative** limit price, on the combo
tick."""),
    code("""
from handbook_ibkr.contracts import spxw_option, qualify_all
from handbook_ibkr.marketdata import snapshot, check_quote
from handbook_ibkr.orders import Leg, build_combo, limit_order, whatif
from handbook_ibkr.pricing import credit_limit_price

lp, sp, sc, lc = (spxw_option(expiry, s.long_put, "P"), spxw_option(expiry, s.short_put, "P"),
                  spxw_option(expiry, s.short_call, "C"), spxw_option(expiry, s.long_call, "C"))
qualify_all(ib, [lp, sp, sc, lc])
q = dict(zip(["lp", "sp", "sc", "lc"], snapshot(ib, [lp, sp, sc, lc])))
for x in q.values():
    check_quote(x, MAX_SPREAD_PCT)
credit = q["sp"].mid + q["sc"].mid - q["lp"].mid - q["lc"].mid
limit = credit_limit_price(credit)
bag = build_combo("SPX", [Leg(sp, "SELL"), Leg(sc, "SELL"), Leg(lp, "BUY"), Leg(lc, "BUY")])
order = limit_order("BUY", QTY, limit, ORDER_REF, ACCOUNT)
risk = condor_risk(-limit, s, QTY)
print(f"mid credit {credit:.2f} -> BUY BAG {QTY} @ {order.lmtPrice} (a credit of {-order.lmtPrice:.2f})")
print({k: round(v, 2) for k, v in risk.items()})
"""),
    md("""
## 4. whatIf: IB's margin preview (nothing is placed)"""),
    code("""
st = whatif(session, bag, order)
print("initial margin change", st.initMarginChange, "| commission", st.commission, "|", st.warningText or "")
"""),
    md("""
## 5. Send to PAPER only after the gates and your typed confirmation
`place_and_wait` waits for a fill or times out, then cancels and confirms the cancel."""),
    code("""
from handbook_ibkr.paper_guard import authorize_send
from handbook_ibkr.orders import place_and_wait

ok_time, why = clock.can_open_new_position()
summary = (f"PAPER {masked(ACCOUNT)}: BUY {QTY} BAG SPXW {expiry} "
           f"{s.long_put:g}/{s.short_put:g}P {s.short_call:g}/{s.long_call:g}C @ {order.lmtPrice}  "
           f"max loss ${risk['max_loss']:,.0f}")
res = None
if DRY_RUN:
    print("DRY-RUN: nothing sent.\\n" + summary)
elif not CONNECTED:
    print("Offline demo: nothing to send to.")
elif not ok_time:
    print("Not sending:", why)
else:
    permit = authorize_send(session, summary, opted_in=True)   # typed phrase + expected-account match
    if permit is None:
        print("Not authorized (no typed confirmation, read-only session, or no expected account). Nothing sent.")
    else:
        require_paper_account(ACCOUNT)          # check again right before sending
        order.transmit = True                   # a held order is not a sent order
        res = place_and_wait(ib, bag, order, fill_timeout_s=60, permit=permit)
        print(res.status, "filled", res.filled, "avg", res.avg_price)
"""),
    md("""
## 6. Read back: order status, fills, commissions, positions
The book's screenshots of this order come from a paper TWS session and are not distributed here."""),
    code("""
if res is not None:
    t = res.trade
    print("status:", t.orderStatus.status, "| filled", t.orderStatus.filled, "| remaining", t.orderStatus.remaining)
    for f in t.fills:
        cr = f.commissionReport
        print(f.contract.localSymbol or f.contract.secType, f.execution.side, f.execution.shares,
              "@", f.execution.price, "| commission", getattr(cr, "commission", None))
    for p in ib.positions(ACCOUNT):
        if p.contract.symbol == "SPX":
            print("position", p.contract.localSymbol, p.position, "avg cost", p.avgCost)
else:
    print("No order was sent, so there is nothing to read back.")
"""),
    md("""
## 7. Disconnect
Exits are a separate decision (see Example 3 for the alert-only pre-close check)."""),
    code("""
ib.disconnect()
"""),
]


README = """\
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
"""


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, cells in NOTEBOOKS.items():
        nb = nbf.v4.new_notebook()
        nb["cells"] = _stable_ids(cells, name)
        nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                          "language_info": {"name": "python"}}
        nbf.write(nb, OUT / f"{name}.ipynb")
    (OUT / "README.md").write_text(README)


if __name__ == "__main__":
    main()
