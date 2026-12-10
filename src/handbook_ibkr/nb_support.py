"""Notebook/script helper: offline demo by default, a local PAPER session only on explicit opt-in.

``connect_or_demo`` never connects unless the caller passes ``allow_connection=True`` AND the
reader has named the expected paper account in the ``EXPECTED_PAPER_ACCOUNT`` environment
variable. Any failure (nothing listening, a non-paper account, a mismatch) falls back to the
synthetic ``DemoIB``, so a notebook still runs and never touches a live session.
"""

from __future__ import annotations

from .demo import DemoIB
from .paper_guard import (
    DEFAULT_PAPER_PORT,
    PaperSession,
    connect_paper,
    expected_account_from_env,
)


def demo_session(readonly: bool = False) -> PaperSession:
    ib = DemoIB()
    return PaperSession(ib, ib.managedAccounts()[0], False, readonly)


def connect_or_demo(*, allow_connection: bool = False, readonly: bool = True, client_id: int = 41,
                    port: int = DEFAULT_PAPER_PORT) -> tuple[PaperSession, bool]:
    """Return ``(session, connected)``. ``connected`` is False for the synthetic demo."""
    if allow_connection is True:
        expected = expected_account_from_env()
        if expected is None:
            print("No EXPECTED_PAPER_ACCOUNT set: using the OFFLINE DEMO (synthetic numbers).")
        else:
            try:
                session = connect_paper(allow_connection=True, client_id=client_id, readonly=readonly,
                                        expected_account=expected, port=port, timeout=4)
                return session, True
            except Exception as exc:  # nothing listening, not paper, mismatch, timeout
                print(f"Paper session unavailable ({type(exc).__name__}): using the OFFLINE DEMO.")
    return demo_session(readonly), False
