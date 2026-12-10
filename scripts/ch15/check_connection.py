#!/usr/bin/env python3
"""Chapter 15: read-only connectivity check for a local PAPER TWS/Gateway. Requests NO order actions.

    python scripts/ch15/check_connection.py --demo             # offline, synthetic output (default)
    python scripts/ch15/check_connection.py --connect-paper    # explicit opt-in, read-only session

Connected mode needs the environment variable EXPECTED_PAPER_ACCOUNT (your paper account code; keep
it out of files and repositories). The script connects with ``readonly=True``, refuses a session
whose managed accounts are not all paper (DU/DF) or do not include that account, prints only masked
account codes, asks for the SPX index level and reports which data type arrived (live, frozen,
delayed). It never imports order code and never sends, modifies or cancels anything. Pair it with
TWS's own "Read-Only API" setting.

Exit codes: 0 = OK, 1 = WARN (delayed/unavailable data or notable broker messages), 3 = could not run.
Educational use only. Not investment advice.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from handbook_ibkr.paper_guard import (  # noqa: E402
    DEFAULT_PAPER_PORT,
    NotPaperAccount,
    connect_paper,
    expected_account_from_env,
    mask_account,
    mask_account_ids,
)

DATA_TYPES = {1: "LIVE", 2: "FROZEN", 3: "DELAYED", 4: "DELAYED-FROZEN"}
# Paraphrased hints for the messages the book's Table 15-2 discusses. Read the complete message.
HINTS = {
    354: "Not subscribed to the requested market data (see your market-data subscriptions).",
    10090: "Part of the requested data is not available without a subscription; delayed data may be shown.",
    10167: "Not subscribed; delayed data shown instead. Prices may be 15 minutes old.",
    10197: "No market data during a competing live session. Do not log out the other session to get a quote.",
}


def render(host: str, port: int, readonly: bool, server_version, account: str, last, data_type,
           hints: list[str]) -> tuple[list[str], int]:
    kind = DATA_TYPES.get(data_type, "UNKNOWN")
    shown = "n/a" if last is None else f"{last:,.2f}"
    lines = [
        f"TWS {host}:{port} | connected: True | {'read-only' if readonly else 'read-write'} session",
        f"server version {server_version}",
        f"paper account {mask_account(account)} (DU/DF guard passed)",
        f"SPX {shown} ({kind} data)",
        *hints,
    ]
    warn = last is None or kind != "LIVE" or bool(hints)
    lines.append(f"result: {'WARN' if warn else 'OK'} (nothing was ordered or changed)")
    return lines, 1 if warn else 0


def demo() -> int:
    print("OFFLINE DEMO: synthetic values")
    lines, code = render("127.0.0.1", DEFAULT_PAPER_PORT, True, 178, "DUSYNTH01", 6000.0, 3,
                         ["hint 10167: " + HINTS[10167]])
    print("\n".join(lines))
    return code


def connected(args) -> int:
    from ib_async import Index

    expected = expected_account_from_env()
    if expected is None:
        print("REFUSED: set EXPECTED_PAPER_ACCOUNT to your paper account code.")
        return 3
    messages: list[str] = []
    try:
        session = connect_paper(allow_connection=True, client_id=args.client_id, readonly=True,
                                expected_account=expected, port=args.port)
    except NotPaperAccount as exc:
        print(f"REFUSED: {exc}")
        return 3
    except Exception as exc:  # nothing listening, timeout, permissions
        print(f"could not connect: {type(exc).__name__}")
        return 3
    ib = session.ib

    def on_error(_req, code, msg, _contract):
        if int(code) in HINTS:
            messages.append(f"hint {int(code)}: {HINTS[int(code)]}")
        elif int(code) not in (2104, 2106, 2158):  # routine "data farm connected" notices
            messages.append(f"broker message {int(code)}: {mask_account_ids(str(msg))[:160]}")

    ib.errorEvent += on_error
    try:
        ib.reqMarketDataType(args.market_data_type)
        spx = Index("SPX", "CBOE", "USD")
        ib.qualifyContracts(spx)
        [ticker] = ib.reqTickers(spx)
        last = ticker.last if ticker.last == ticker.last and ticker.last else None
        lines, code = render("127.0.0.1", args.port, True, ib.client.serverVersion(), session.account,
                             last, getattr(ticker, "marketDataType", None), list(dict.fromkeys(messages)))
        print("\n".join(lines))
        return code
    finally:
        ib.disconnect()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--demo", action="store_true", help="offline synthetic output, no TWS (default)")
    p.add_argument("--connect-paper", action="store_true", help="explicit opt-in: read a local PAPER session")
    p.add_argument("--port", type=int, default=DEFAULT_PAPER_PORT)
    p.add_argument("--client-id", type=int, default=82)
    p.add_argument("--market-data-type", type=int, default=1, help="1 live, 3 delayed")
    args = p.parse_args(argv)
    if args.demo and args.connect_paper:
        p.error("choose --demo or --connect-paper, not both")
    return connected(args) if args.connect_paper else demo()


if __name__ == "__main__":
    sys.exit(main())
