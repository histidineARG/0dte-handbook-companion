"""Offline tests for scripts/ch15, scripts/ch16 and the order snippets. No network, no real IB."""

import importlib.util
import re
import sys
from pathlib import Path

import pytest

from handbook_ibkr.paper_guard import (
    CONFIRM_PHRASE,
    PaperSession,
    SendNotAuthorized,
    authorize_send,
)
from tests.conftest import FakeIB

pytestmark = pytest.mark.usefixtures("no_network")
ROOT = Path(__file__).resolve().parents[1]
CH15 = ROOT / "scripts" / "ch15"


def load(path: Path, name: str):
    if str(path.parent) not in sys.path:
        sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def demos():
    return load(CH15 / "run_order_demos.py", "run_order_demos")


@pytest.fixture
def permit():
    session = PaperSession(FakeIB(), "DUTEST001", True, False)
    return session, authorize_send(session, "s", opted_in=True, input_fn=lambda _: CONFIRM_PHRASE)


def test_offline_demo_builds_but_sends_nothing(demos, capsys):
    assert demos.main([]) == 0
    out = capsys.readouterr().out
    assert "no order was sent" in out and "transmit=False" in out
    assert re.search(r"DU[A-Z0-9]{4,}", out) is None  # no unmasked account code is printed


def test_execute_paper_refuses_without_expected_account(demos, monkeypatch, capsys):
    monkeypatch.delenv("EXPECTED_PAPER_ACCOUNT", raising=False)
    assert demos.main(["--execute-paper"]) == 3
    assert "REFUSED" in capsys.readouterr().out


def test_snippets_require_a_permit_and_hold_by_default(demos):
    from snippets.attach_take_profit import attach_take_profit
    from snippets.bracket_take_profit import build_bracket, place_bracket
    from snippets.modify_limit import modify_limit
    from snippets.place_limit import build_resting_buy, place_resting_buy

    ib = FakeIB()
    assert build_resting_buy("DUTEST001", 1.0).transmit is False
    with pytest.raises(SendNotAuthorized):
        place_resting_buy(ib, object(), "DUTEST001", 1.0)
    with pytest.raises(SendNotAuthorized):
        place_bracket(ib, object(), "DUTEST001", 1.0, 2.0, 0.5)
    with pytest.raises(SendNotAuthorized):
        attach_take_profit(ib, object(), "DUTEST001", 5, 1, 2.0, transmit=True)
    held = attach_take_profit(ib, object(), "DUTEST001", 5, 1, 2.0)
    assert held.transmit is False and held.parentId == 5 and ib.placed == []
    parent, tp, sl = build_bracket("DUTEST001", 1.0, 2.0, 0.5, (11, 12, 13))
    assert [o.transmit for o in (parent, tp, sl)] == [False, False, True]
    assert tp.parentId == sl.parentId == 11 and tp.ocaGroup == sl.ocaGroup
    assert ib.placed == []
    held_order = build_resting_buy("DUTEST001", 1.0)
    with pytest.raises(SendNotAuthorized):
        modify_limit(ib, object(), type("T", (), {"order": held_order})(), 1.1)


def test_permit_for_one_account_cannot_send_for_another(demos, permit):
    from snippets.place_limit import place_resting_buy

    session, p = permit
    with pytest.raises(SendNotAuthorized):
        place_resting_buy(session.ib, object(), "DFOTHER009", 1.0, permit=p)
    assert session.ib.placed == []


def test_connected_sequence_with_a_fake_session(demos, permit, monkeypatch):
    session, p = permit
    monkeypatch.setattr(demos, "cancel_order", lambda ib, trade, timeout_s=15: ib.cancelOrder(trade.order) or "Cancelled")
    demos.run_paper_demo(session, p, object(), {"ask": 20.0})
    ib = session.ib
    assert len(ib.placed) == 1 + 3  # the resting order (the modify re-sends it) + the 3-order bracket
    assert all(t.order.account == "DUTEST001" for t in ib.placed)
    assert all(t.order.orderRef.startswith(demos.DEMO_REFS) for t in ib.placed)


def test_rest_price_stays_well_below_the_ask(demos):
    assert demos.rest_price(20.0) == 5.0 and demos.rest_price(None) == 0.5
    assert demos.round_opt(2.97) == 2.95 and demos.round_opt(3.04) == 3.0


def test_check_connection_demo_and_refusal(monkeypatch, capsys):
    mod = load(CH15 / "check_connection.py", "check_connection")
    assert mod.main(["--demo"]) == 1  # the synthetic sample shows delayed data, so WARN
    out = capsys.readouterr().out
    assert "OFFLINE DEMO" in out and "DU****" in out and "nothing was ordered" in out
    monkeypatch.delenv("EXPECTED_PAPER_ACCOUNT", raising=False)
    assert mod.main(["--connect-paper"]) == 3
    assert "REFUSED" in capsys.readouterr().out
    lines, code = mod.render("127.0.0.1", 7497, True, 178, "DUTEST001", 6000.0, 1, [])
    assert code == 0 and lines[-1].startswith("result: OK")
    assert mod.render("127.0.0.1", 7497, True, 178, "DUTEST001", None, 1, [])[1] == 1


def test_preclose_demo_exit_codes_and_refusal(monkeypatch, capsys):
    mod = load(ROOT / "scripts" / "ch16" / "preclose_risk_check.py", "preclose")
    assert mod.main(["--demo"]) == 2 and "alerts only" in capsys.readouterr().out
    assert mod.main([]) == 2  # the offline demo is the default
    monkeypatch.delenv("EXPECTED_PAPER_ACCOUNT", raising=False)
    assert mod.main(["--connect-paper"]) == 3
    with pytest.raises(SystemExit):
        mod.main(["--demo", "--connect-paper"])


def test_scripts_import_no_order_code_where_promised():
    for name in ("scripts/ch15/check_connection.py", "scripts/ch16/preclose_risk_check.py"):
        text = (ROOT / name).read_text()
        assert not re.search(r"placeOrder|handbook_ibkr\.orders|whatIf|LimitOrder|cancelOrder", text), name
