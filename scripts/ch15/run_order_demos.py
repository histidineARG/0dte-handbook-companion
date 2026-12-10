#!/usr/bin/env python3
"""Chapter 15 order-setup demo: place, change, cancel and bracket ONE resting paper order.

    python scripts/ch15/run_order_demos.py                 # OFFLINE: builds the orders, sends nothing
    python scripts/ch15/run_order_demos.py --execute-paper # local PAPER session, typed confirmation

PAPER ONLY. The default run is offline and synthetic. ``--execute-paper`` additionally needs:

* the environment variable EXPECTED_PAPER_ACCOUNT (your paper account code; keep it out of files),
* a session whose managed accounts are all paper (DU/DF) and include that account,
* the typed confirmation phrase SEND TO PAPER.

Every order is one contract, priced to rest, and cancelled again. The script never sends a marketable
order and never trades a position back: if a fill happens anyway (stale quotes make that possible),
close it yourself in TWS. Account codes are printed masked. It uses ib_async.

Educational use only. Not investment advice.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from snippets.attach_take_profit import attach_take_profit  # noqa: E402
from snippets.bracket_take_profit import build_bracket, place_bracket  # noqa: E402
from snippets.cancel_order import DONE, cancel_order  # noqa: E402
from snippets.delayed_quote import delayed_bid_ask  # noqa: E402
from snippets.modify_limit import modify_limit  # noqa: E402
from snippets.place_limit import build_resting_buy, place_resting_buy  # noqa: E402

from handbook_ibkr.clock import ET  # noqa: E402
from handbook_ibkr.contracts import spx_index, spxw_chain, spxw_option  # noqa: E402
from handbook_ibkr.marketdata import index_price  # noqa: E402
from handbook_ibkr.paper_guard import (  # noqa: E402
    DEFAULT_PAPER_PORT,
    NotPaperAccount,
    PaperSession,
    authorize_send,
    connect_paper,
    expected_account_from_env,
    mask_account,
    mask_account_ids,
)

CLIENT_ID = 963
DEMO_REFS = ("ch15-rest", "ch15-bracket", "ch15-tp")


def say(msg: str) -> None:
    print(msg, flush=True)


def round_opt(price: float) -> float:
    """SPX option tick is 0.05 below 3 and 0.10 at or above 3."""
    tick = 0.05 if price < 3 else 0.10
    return round(round(price / tick) * tick, 2)


def describe(trade) -> str:
    order, status = trade.order, trade.orderStatus
    aux = getattr(order, "auxPrice", None)
    stop = aux if isinstance(aux, (int, float)) and 0 < aux < 1e6 else None
    return (
        f"id={order.orderId} {order.action} qty={order.totalQuantity} lmt={order.lmtPrice} stop={stop} "
        f"parentId={order.parentId} oca={order.ocaGroup or '-'} status={status.status} "
        f"filled={status.filled} account={mask_account(order.account)}"
    )


def pick_contract(ib, spot: float | None = None):
    """The SPXW call nearest the index level, for today's ET date (or the next listed expiry)."""
    idx = spx_index()
    ib.qualifyContracts(idx)
    spot = index_price(ib, idx) if spot is None else spot
    chain = spxw_chain(ib, idx)
    today = datetime.now(ET).strftime("%Y%m%d")
    expiry = today if today in chain.expirations else min(e for e in chain.expirations if e >= today)
    strike = min(chain.strikes, key=lambda k: (abs(k - spot), k))
    contract = spxw_option(expiry, strike, "C")
    ib.qualifyContracts(contract)
    return contract, spot, expiry


def rest_price(ask: float | None) -> float:
    """A limit well under the ask so the order should rest (illustrative: a quarter of the ask)."""
    return 0.50 if ask is None else round_opt(max(0.05, ask * 0.25))


def run_offline() -> int:
    """Build every order object of the demo. Nothing is sent and nothing connects."""
    from handbook_ibkr.demo import DemoIB

    say("OFFLINE DEMO: synthetic quotes; nothing is sent, nothing connects")
    ib = DemoIB()
    contract, spot, expiry = pick_contract(ib)
    (ticker,) = ib.reqTickers(contract)
    account = ib.managedAccounts()[0]
    rest_px = rest_price(ticker.ask)
    say(f"contract SPXW {expiry} {contract.strike:g}C | SPX {spot:.2f} | ask {ticker.ask} (synthetic)")
    order = build_resting_buy(account, rest_px)
    say(f"== resting limit (built, transmit={order.transmit}) == BUY 1 @ {order.lmtPrice}")
    new_px = round_opt(rest_px + 0.10)
    say(f"== modify == the same order id would be sent again with limit {rest_px} -> {new_px}")
    ids = (1, 2, 3)  # placeholders; a connected run takes real ids from TWS
    parent, tp, sl = build_bracket(account, rest_px, round_opt(rest_px * 2),
                                   round_opt(max(0.05, rest_px * 0.5)), ids)
    say("== bracket (built, ids are placeholders) ==")
    for o in (parent, tp, sl):
        lmt = o.lmtPrice if o.orderType == "LMT" else "-"
        stop = o.auxPrice if o.orderType == "STP" else "-"
        say(f"id={o.orderId} {o.action} {o.orderType} lmt={lmt} stop={stop} "
            f"parentId={o.parentId} oca={o.ocaGroup or '-'} transmit={o.transmit} (nothing sent)")
    say("== take-profit setup (not transmitted) ==")
    attach_take_profit(ib, contract, account, parent.orderId, 1, round_opt(rest_px * 2), transmit=False)
    say("OFFLINE DEMO complete: no order was sent. Use --execute-paper only on a paper session.")
    return 0


def our_trades(ib):
    ib.reqAllOpenOrders()
    ib.sleep(0.4)
    return [t for t in ib.openTrades() if (t.order.orderRef or "").startswith(DEMO_REFS)]


def cancel_ours(ib) -> None:
    for trade in our_trades(ib):
        if trade.orderStatus.status not in DONE:
            ib.cancelOrder(trade.order)
    ib.sleep(2)
    left = [t for t in our_trades(ib) if t.orderStatus.status not in DONE]
    say("demo orders still working: " + (", ".join(describe(t) for t in left) or "none"))


def book_lines(ib) -> str:
    held = [f"{p.contract.localSymbol or p.contract.symbol} qty={p.position}"
            for p in ib.positions() if abs(float(p.position)) > 1e-9]
    return "positions=" + (", ".join(held) or "flat") + " open_demo_orders=" + str(len(our_trades(ib)))


def run_paper_demo(session: PaperSession, permit, contract, quote: dict) -> None:
    """The connected sequence. ``permit`` comes from ``authorize_send``; ``session.ib`` may be a fake in tests."""
    ib, account = session.ib, session.account
    rest_px = rest_price(quote.get("ask"))
    say("== place resting limit ==")
    trade = place_resting_buy(ib, contract, account, rest_px, permit=permit)
    for _ in range(12):
        ib.sleep(0.25)
        if trade.orderStatus.status not in {"PendingSubmit", "ApiPending"}:
            break
    say(f"rest status={trade.orderStatus.status}")
    new_px = round_opt(rest_px + 0.10)
    if trade.orderStatus.status in {"Submitted", "PreSubmitted"}:
        say(f"== modify limit {rest_px} -> {new_px} ==")
        trade = modify_limit(ib, contract, trade, new_px, permit=permit)
        say(f"cancel status={cancel_order(ib, trade)}")
    else:
        say(f"resting order not working ({trade.orderStatus.status}); modify skipped")
    say("== bracket (resting parent, children linked) ==")
    trades = place_bracket(ib, contract, account, rest_px, round_opt(rest_px * 2),
                           round_opt(max(0.05, rest_px * 0.5)), permit=permit)
    for t in trades:
        if t.orderStatus.status not in DONE:
            cancel_order(ib, t)
    say("== take-profit setup (not transmitted) ==")
    attach_take_profit(ib, contract, account, trades[0].order.orderId, 1, round_opt(rest_px * 2),
                       transmit=False)


def run_paper(args) -> int:
    expected = expected_account_from_env()
    if expected is None:
        say("REFUSED: set EXPECTED_PAPER_ACCOUNT to your paper account code.")
        return 3
    say("DATA=DELAYED requested; prices can be 15 minutes old")
    try:
        session = connect_paper(allow_connection=True, client_id=CLIENT_ID, readonly=False,
                                expected_account=expected, port=args.port)
    except NotPaperAccount as exc:
        say(f"REFUSED: {exc}")
        return 3
    except Exception as exc:
        say(f"could not connect: {type(exc).__name__}")
        return 3
    ib = session.ib
    seen: set = set()

    def on_err(_req, code, msg, _contract):
        text = mask_account_ids(str(msg).replace("\n", " "))
        if (int(code), text[:140]) not in seen:
            seen.add((int(code), text[:140]))
            say(f"api {code}: {text[:180]}")

    ib.errorEvent += on_err
    contract = None
    try:
        say(f"paper ok masked={mask_account(session.account)}")
        ib.reqMarketDataType(3)
        contract, spot, expiry = pick_contract(ib)
        quote = delayed_bid_ask(ib, contract)
        say(f"contract SPXW {expiry} {contract.strike:g}C | SPX ref {spot:.2f} | "
            f"DELAYED source={quote['source']} bid={quote['bid']} ask={quote['ask']}")
        summary = (f"PAPER {mask_account(session.account)}: resting BUY 1 SPXW {expiry} {contract.strike:g}C "
                   f"@ ~{rest_price(quote['ask'])}, modify, cancel, then a bracket and its cancel")
        permit = authorize_send(session, summary, opted_in=True)
        if permit is None:
            say("Not authorized (typed phrase not given, or session not eligible). Nothing sent.")
            return 0
        run_paper_demo(session, permit, contract, quote)
        return 0
    finally:
        if contract is not None:
            try:
                cancel_ours(ib)
                say("FINAL " + book_lines(ib))
                say("If a position shows above, a demo order filled: close it yourself in TWS.")
            except Exception as exc:
                say(f"cleanup error {type(exc).__name__}")
        ib.disconnect()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--execute-paper", action="store_true",
                   help="explicit opt-in: send the demo orders to a local PAPER session")
    p.add_argument("--port", type=int, default=DEFAULT_PAPER_PORT)
    args = p.parse_args(argv)
    return run_paper(args) if args.execute_paper else run_offline()


if __name__ == "__main__":
    sys.exit(main())
