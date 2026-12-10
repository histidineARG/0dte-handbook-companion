"""The paper-only guard: DU/DF accounts only, exact expected-account match, no silent connection."""

from types import SimpleNamespace

import pytest

from handbook_ibkr import paper_guard as g
from handbook_ibkr.orders import Leg, limit_order, place_and_wait, whatif
from handbook_ibkr.paper_guard import (
    NotPaperAccount,
    PaperSession,
    SendNotAuthorized,
    SendPermit,
    authorize_send,
)

pytestmark = pytest.mark.usefixtures("no_network")


@pytest.mark.parametrize("acct", ["DUTEST001", "DFTEST002", " dutest003 "])
def test_paper_prefixes_accepted(acct):
    assert g.is_paper_account(acct)


@pytest.mark.parametrize("acct", ["", None, "U1234567", "DU", "XDU1234", "DX12345", "ABC"])
def test_everything_else_is_refused(acct):
    assert not g.is_paper_account(acct)
    with pytest.raises(NotPaperAccount):
        g.require_paper_account(acct or "")


def test_mask_never_prints_more_than_two_letters():
    assert g.mask_account("DUTEST001") == "DU****"
    assert g.mask_account("") == "<none>"
    text = g.mask_account_ids("Account DUTEST001 and DF1234567 and U1234567 rejected")
    assert "TEST001" not in text and "1234567" not in text


def test_assert_paper_accounts_requires_all_paper_and_exact_expected():
    assert g.assert_paper_accounts(["DUTEST001"]) == "DUTEST001"
    assert g.assert_paper_accounts(["DUTEST001", "DFTEST002"], "DFTEST002") == "DFTEST002"
    with pytest.raises(NotPaperAccount):  # one live account taints the whole session
        g.assert_paper_accounts(["DUTEST001", "U1234567"], "DUTEST001")
    with pytest.raises(NotPaperAccount):
        g.assert_paper_accounts(["DUTEST001", "DFTEST002"])  # ambiguous without an expected account
    with pytest.raises(NotPaperAccount):
        g.assert_paper_accounts(["DUTEST001"], "DUOTHER009")
    with pytest.raises(NotPaperAccount):
        g.assert_paper_accounts([])


def test_expected_account_comes_from_the_environment_only():
    assert g.expected_account_from_env({"EXPECTED_PAPER_ACCOUNT": " DUTEST001 "}) == "DUTEST001"
    assert g.expected_account_from_env({}) is None


def test_connect_requires_explicit_opt_in_and_loopback():
    with pytest.raises(PermissionError):
        g.connect_paper(allow_connection=False, client_id=1)
    with pytest.raises(PermissionError):
        g.connect_paper(allow_connection=True, client_id=1, host="10.0.0.5")
    with pytest.raises(ValueError):
        g.connect_paper(allow_connection=True, client_id=True)


def test_connect_refuses_live_session_and_disconnects(monkeypatch):
    class LiveIB:
        disconnected = False

        def connect(self, *a, **k):
            pass

        def managedAccounts(self):
            return ["U1234567"]

        def isConnected(self):
            return True

        def disconnect(self):
            LiveIB.disconnected = True

    import ib_async

    monkeypatch.setattr(ib_async, "IB", LiveIB)
    with pytest.raises(NotPaperAccount):
        g.connect_paper(allow_connection=True, client_id=1, expected_account="U1234567")
    assert LiveIB.disconnected


def make_session(expected=True, readonly=False, account="DUTEST001"):
    return PaperSession(SimpleNamespace(), account, expected, readonly)


def test_authorize_send_gates():
    typed = lambda _prompt: g.CONFIRM_PHRASE  # noqa: E731
    assert authorize_send(make_session(), "s", opted_in=False, input_fn=typed) is None
    assert authorize_send(make_session(expected=False), "s", opted_in=True, input_fn=typed) is None
    assert authorize_send(make_session(readonly=True), "s", opted_in=True, input_fn=typed) is None
    assert authorize_send(make_session(), "s", opted_in=True, input_fn=lambda _: "yes") is None
    assert authorize_send(make_session(), "s", opted_in=True, input_fn=lambda _: "") is None
    with pytest.raises(NotPaperAccount):
        authorize_send(make_session(account="U1234567"), "s", opted_in=True, input_fn=typed)
    permit = authorize_send(make_session(), "s", opted_in=True, input_fn=typed)
    assert isinstance(permit, SendPermit) and permit.account == "DUTEST001"


def test_orders_are_held_by_default_and_sending_needs_a_permit():
    from tests.conftest import FakeIB

    order = limit_order("BUY", 1, 1.234, "t-1", "DUTEST001")
    assert order.transmit is False and order.lmtPrice == 1.23
    ib = FakeIB()
    with pytest.raises(SendNotAuthorized):
        place_and_wait(ib, object(), order)
    with pytest.raises(SendNotAuthorized):
        place_and_wait(ib, object(), order, permit="yes")
    permit = authorize_send(make_session(), "s", opted_in=True, input_fn=lambda _: g.CONFIRM_PHRASE)
    with pytest.raises(SendNotAuthorized):  # still held: transmit was never turned on
        place_and_wait(ib, object(), order, permit=permit)
    other = limit_order("BUY", 1, 1.0, "t-2", "DFTEST002", transmit=True)
    with pytest.raises(SendNotAuthorized):  # permit is for a different account
        place_and_wait(ib, object(), other, permit=permit)
    assert ib.placed == []
    order.transmit = True
    res = place_and_wait(ib, object(), order, fill_timeout_s=0, permit=permit)
    assert len(ib.placed) == 1 and res.status == "Cancelled"  # timed out, cancelled, cancel confirmed


def test_whatif_needs_a_paper_session():
    from tests.conftest import FakeIB

    with pytest.raises(SendNotAuthorized):
        whatif(FakeIB(), object(), object())
    out = whatif(PaperSession(FakeIB(), "DUTEST001", True, False), object(), object())
    assert out.initMarginChange == "0"


def test_forged_permit_is_rejected():
    permit = SendPermit("DUTEST001", object())
    with pytest.raises(SendNotAuthorized):
        permit.check("DUTEST001")
    assert Leg(object(), "BUY").ratio == 1
