#!/usr/bin/env python3
"""Chapter 16, Example 3: pre-close risk check. ALERTS ONLY - it never closes anything.

Compares short option strikes with the SPX index level and the time left to the close
(America/New_York) and prints alerts. It imports no order code and never sends, modifies or
cancels an order.

    python scripts/ch24/preclose_risk_check.py --demo              # offline, synthetic (the default)
    python scripts/ch24/preclose_risk_check.py --connect-paper     # local PAPER session, read-only API
    python scripts/ch24/preclose_risk_check.py --demo --log logs/preclose.log

``--connect-paper`` needs the environment variable EXPECTED_PAPER_ACCOUNT (your paper
account code, never written to a file). The check refuses a session whose managed accounts are not
all paper (DU/DF) or do not include that account. In connected mode it reads option positions and
the SPX level (market data and account data of the paper account).

Exit codes (useful for cron/systemd): 0 = OK, 1 = WARN, 2 = ALERT, 3 = could not run.
Every threshold below is an illustrative example, not a recommendation.
Educational use only. Not investment advice.
"""

from __future__ import annotations

import argparse
import logging
import sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from handbook_ibkr.ai_tws import (  # noqa: E402
    OptionPosition,
    RiskLimits,
    evaluate_preclose,
    option_positions,
    zero_dte_expiry,
)
from handbook_ibkr.clock import ET, minutes_to_close, now_et  # noqa: E402
from handbook_ibkr.paper_guard import (  # noqa: E402
    DEFAULT_PAPER_PORT,
    NotPaperAccount,
    connect_paper,
    expected_account_from_env,
    mask_account,
)

EXIT = {"OK": 0, "WARN": 1, "ALERT": 2}
DEMO_ACCOUNT = "DUSYNTH01"  # placeholder, not a real account
log = logging.getLogger("preclose")


def demo_positions(now: datetime, spot: float) -> list[OptionPosition]:
    """Synthetic iron condor expiring today with the put side under pressure (demo only)."""
    exp = zero_dte_expiry(now)
    tomorrow = zero_dte_expiry(now + timedelta(days=1))
    base = round(spot / 5) * 5
    return [
        OptionPosition("SPX", exp, base - 10, "P", -1, -0.38),
        OptionPosition("SPX", exp, base - 35, "P", 1, -0.09),
        OptionPosition("SPX", exp, base + 60, "C", -1, 0.04),
        OptionPosition("SPX", exp, base + 85, "C", 1, 0.01),
        OptionPosition("SPX", tomorrow, base - 100, "P", -1, -0.05),
    ]


def read_paper_session(args) -> tuple[list[OptionPosition], float, str]:
    from handbook_ibkr.contracts import spx_index
    from handbook_ibkr.marketdata import index_price

    expected = expected_account_from_env()
    if expected is None:
        raise NotPaperAccount("set EXPECTED_PAPER_ACCOUNT to your paper account code")
    session = connect_paper(allow_connection=True, client_id=args.client_id, readonly=True,
                            expected_account=expected, port=args.port)
    ib = session.ib
    try:
        ib.reqMarketDataType(args.market_data_type)
        idx = spx_index()
        ib.qualifyContracts(idx)
        spot = index_price(ib, idx)
        return option_positions(ib, session.account), spot, session.account
    finally:
        ib.disconnect()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--demo", action="store_true", help="offline synthetic positions, no TWS (default)")
    p.add_argument("--connect-paper", action="store_true",
                   help="explicit opt-in: read a local PAPER session (read-only API connection)")
    p.add_argument("--port", type=int, default=DEFAULT_PAPER_PORT)
    p.add_argument("--client-id", type=int, default=81)
    p.add_argument("--market-data-type", type=int, default=1, help="1 live, 3 delayed")
    p.add_argument("--near-strike-points", type=float, default=RiskLimits.near_strike_points)
    p.add_argument("--minutes-before-close", type=float, default=RiskLimits.minutes_before_close)
    p.add_argument("--max-abs-net-delta", type=float, default=RiskLimits.max_abs_net_delta)
    p.add_argument("--log", help="also append to this log file")
    args = p.parse_args(argv)
    if args.demo and args.connect_paper:
        p.error("choose --demo or --connect-paper, not both")

    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]
    if args.log:
        Path(args.log).parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(args.log))
    logging.basicConfig(level=logging.INFO, handlers=handlers, force=True,
                        format="%(asctime)s %(levelname)s %(message)s")
    logging.getLogger("ib_async").setLevel(logging.CRITICAL)

    limits = RiskLimits(args.near_strike_points, args.minutes_before_close, args.max_abs_net_delta)
    now = now_et()
    try:
        if not args.connect_paper:
            spot = 6000.0
            now = now.replace(hour=15, minute=40, second=0, microsecond=0)
            positions, acct, mins = demo_positions(now, spot), DEMO_ACCOUNT, 20.0
            log.info("OFFLINE DEMO: synthetic positions and prices (pass --connect-paper for a paper session)")
        else:
            positions, spot, acct = read_paper_session(args)
            mins = minutes_to_close(now)
    except NotPaperAccount as exc:
        log.error("REFUSED: %s", exc)
        return 3
    except Exception as exc:  # connection refused, timeout, no market data
        log.error("could not run the check: %s: %s", type(exc).__name__, exc)
        return 3

    rep = evaluate_preclose(positions, spot, now, mins, limits)
    mins_txt = "market closed" if mins is None else f"{mins:.0f} min to close"
    log.info("account %s | %s ET | %s | SPX %.2f | %d option positions | net delta %+.2f",
             mask_account(acct), now.astimezone(ET).strftime("%Y-%m-%d %H:%M"), mins_txt, spot,
             len(positions), rep.net_delta)
    for a in rep.alerts:
        (log.warning if a.level == "WARN" else log.error)("%s %s", a.level, a.message)
    log.info("result: %s (alerts only; nothing was closed or changed)", rep.worst)
    return EXIT[rep.worst]


if __name__ == "__main__":
    sys.exit(main())
