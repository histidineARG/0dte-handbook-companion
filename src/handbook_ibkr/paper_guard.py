"""Paper-only guard shared by every connected script and notebook in this companion.

Rules enforced here (the book's Chapter 15-17 rules, in code):

* A broker account is *paper* only if its code starts with ``DU`` or ``DF``. Anything else is
  refused. A port number proves nothing, because TWS paper and live can listen on the same port.
* Connections go to the local machine only (loopback host) and never happen without an explicit
  opt-in argument from the caller.
* The reader names the expected paper account locally (environment variable
  ``EXPECTED_PAPER_ACCOUNT``, never a file in this repository). Sending an order needs an
  exact match with one of the managed accounts, a typed confirmation and a ``SendPermit``.
* Account codes are printed masked (``DU****``) only.

This is a guard against accidents, not a security boundary: it protects a reader following the
book from a wrong port or a wrong account, not from someone who edits the code.

Nothing here connects at import time. Every order-sending helper in ``handbook_ibkr.orders``
requires the ``SendPermit`` produced by ``authorize_send``; there is no switch for a live account.
"""

from __future__ import annotations

import os
import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

PAPER_PREFIXES = ("DU", "DF")
EXPECTED_ENV = "EXPECTED_PAPER_ACCOUNT"
CONFIRM_PHRASE = "SEND TO PAPER"
LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})
DEFAULT_PAPER_PORT = 7497  # IB's default for a paper TWS; the account check, not the port, decides

_ACCOUNT_LIKE = re.compile(r"\b(?:DU|DF)(?=[A-Z0-9]*\d)[A-Z0-9]{3,}\b|\bU[A-Z]?\d{5,}\b")


class NotPaperAccount(RuntimeError):
    """An account is not a paper account (DU/DF), or does not match the expected one."""


class SendNotAuthorized(RuntimeError):
    """An order-sending helper was called without a valid ``SendPermit``."""


def is_paper_account(account: str | None) -> bool:
    acct = (account or "").strip().upper()
    return len(acct) > 2 and acct.startswith(PAPER_PREFIXES)


def mask_account(account: str | None) -> str:
    """Account code that is safe to print or log: the first two letters only."""
    acct = (account or "").strip()
    return acct[:2] + "****" if acct else "<none>"


def mask_account_ids(text: str) -> str:
    """Replace anything that looks like an account code inside broker message text."""
    return _ACCOUNT_LIKE.sub(lambda m: m.group(0)[:2] + "****", text)


def expected_account_from_env(environ: dict[str, str] | None = None) -> str | None:
    value = (environ if environ is not None else os.environ).get(EXPECTED_ENV, "").strip()
    return value or None


def assert_paper_accounts(accounts: list[str], expected: str | None = None) -> str:
    """Return the one paper account to use, or raise ``NotPaperAccount``.

    Every managed account must be paper (DU/DF). If ``expected`` is given it must be exactly one
    of them. Without ``expected`` the session is accepted only when it manages a single account,
    and the result is good for read-only use; sending needs ``expected`` (see ``authorize_send``).
    """
    accounts = [str(a).strip() for a in accounts]
    if not accounts:
        raise NotPaperAccount("the session reports no managed accounts")
    bad = [a for a in accounts if not is_paper_account(a)]
    if bad:
        raise NotPaperAccount(
            f"refusing: {len(bad)} managed account(s) are not paper (DU/DF), e.g. {mask_account(bad[0])}"
        )
    if expected is not None:
        if expected.strip() not in accounts:
            raise NotPaperAccount("the expected paper account is not managed by this session")
        return expected.strip()
    if len(accounts) != 1:
        raise NotPaperAccount("several paper accounts are managed; set the expected account explicitly")
    return accounts[0]


def require_paper_account(account: str, expected: str | None = None) -> str:
    """Return ``account`` if it is paper (DU/DF) and, when given, equals ``expected``."""
    acct = (account or "").strip()
    if not is_paper_account(acct):
        raise NotPaperAccount(
            f"account {mask_account(acct)} is not a paper account (expected DU... or DF...). "
            "Refusing. Check which TWS/Gateway session this port belongs to."
        )
    if expected is not None and acct != expected.strip():
        raise NotPaperAccount("account does not match the expected paper account")
    return acct


def confirm_send(summary: str, input_fn: Callable[[str], str] = input,
                 phrase: str = CONFIRM_PHRASE) -> bool:
    """Show ``summary`` and require the exact phrase. Anything else means no."""
    answer = input_fn(f"{summary}\nType '{phrase}' to send, anything else cancels: ")
    return answer.strip() == phrase


@dataclass(frozen=True)
class PaperSession:
    """A connected session whose managed accounts were all checked as paper."""

    ib: Any
    account: str
    expected_confirmed: bool  # True only when the account was matched to the reader's expected one
    readonly: bool


@dataclass(frozen=True)
class SendPermit:
    """Proof that a typed confirmation was given for ONE paper account. Create it only through
    ``authorize_send``; every order-sending helper checks it."""

    account: str
    _token: object

    def check(self, order_account: str | None) -> None:
        if not isinstance(self._token, _Token) or not is_paper_account(self.account):
            raise SendNotAuthorized("invalid send permit")
        if (order_account or "").strip() != self.account:
            raise SendNotAuthorized("order account does not match the permit")


class _Token:
    pass


def authorize_send(session: PaperSession, summary: str, *, opted_in: bool,
                   input_fn: Callable[[str], str] = input,
                   phrase: str = CONFIRM_PHRASE) -> SendPermit | None:
    """Return a ``SendPermit`` only if every gate passes; otherwise ``None`` (nothing is sent).

    Gates: explicit opt-in flag, a paper session that is not read-only and whose account matches
    the reader's expected account, an account that is still DU/DF, and the typed phrase.
    """
    if not opted_in:
        return None
    if session.readonly or not session.expected_confirmed:
        return None
    require_paper_account(session.account)
    if not confirm_send(summary, input_fn, phrase):
        return None
    return SendPermit(session.account, _Token())


def connect_paper(*, allow_connection: bool, client_id: int, readonly: bool = True,
                  expected_account: str | None = None, host: str = "127.0.0.1",
                  port: int = DEFAULT_PAPER_PORT, timeout: float = 10.0) -> PaperSession:
    """Connect to a local paper TWS/Gateway. Refuses without ``allow_connection=True``.

    Raises ``NotPaperAccount`` (after disconnecting) unless every managed account is DU/DF and, when
    ``expected_account`` is given, it matches. Read-only by default.
    """
    if allow_connection is not True:
        raise PermissionError("connecting requires allow_connection=True (explicit opt-in)")
    if host not in LOOPBACK_HOSTS:
        raise PermissionError("only a local (loopback) TWS/Gateway is supported")
    if isinstance(client_id, bool) or not isinstance(client_id, int) or client_id < 1:
        raise ValueError("client_id must be a positive integer")
    from ib_async import IB, util

    try:  # a notebook kernel already runs an asyncio loop; ib_async needs it nested
        from IPython import get_ipython

        if get_ipython() is not None:
            util.startLoop()
    except ImportError:
        pass
    ib = IB()
    try:
        ib.connect(host, port, clientId=client_id, readonly=readonly, timeout=timeout)
        account = assert_paper_accounts(list(ib.managedAccounts()), expected_account)
    except BaseException:
        if ib.isConnected():
            ib.disconnect()
        raise
    return PaperSession(ib, account, expected_account is not None, readonly)
