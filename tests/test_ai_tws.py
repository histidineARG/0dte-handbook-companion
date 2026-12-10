"""Offline tests for the Chapter 16 helpers (pure functions and the offline demo backend)."""

import math
from datetime import datetime
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest

from handbook_ibkr import ai_tws as t
from handbook_ibkr.clock import ET
from handbook_ibkr.contracts import spxw_option
from handbook_ibkr.demo import DemoIB

pytestmark = pytest.mark.usefixtures("no_network")


def test_expiry_is_the_new_york_date_and_naive_time_is_refused():
    late_utc = datetime(2026, 12, 11, 2, 30, tzinfo=ZoneInfo("UTC"))  # still Dec 10 in New York
    assert t.zero_dte_expiry(late_utc) == "20261210"
    shanghai = datetime(2026, 12, 10, 23, 0, tzinfo=ZoneInfo("Asia/Shanghai"))  # Dec 10 10:00 ET
    assert t.zero_dte_expiry(shanghai) == "20261210"
    with pytest.raises(ValueError):
        t.zero_dte_expiry(datetime(2026, 12, 10, 12, 0))


def test_paper_account_helpers_accept_du_and_df_only():
    assert t.require_paper_account("DUTEST001") == "DUTEST001"
    assert t.require_paper_account("DFTEST002") == "DFTEST002"
    with pytest.raises(t.NotPaperAccount):
        t.require_paper_account("U1234567")
    assert t.masked("DUTEST001") == "DU****"
    assert t.confirm_send("s", input_fn=lambda _: "SEND TO PAPER") is True
    assert t.confirm_send("s", input_fn=lambda _: "send to paper") is False


def test_contract_checks_catch_common_ai_mistakes():
    good = spxw_option("20261210", 6000, "C")
    t.check_spxw_option(good, "20261210")
    for field, value in (("tradingClass", "SPX"), ("symbol", "SPXW"), ("multiplier", "10")):
        bad = spxw_option("20261210", 6000, "C")
        setattr(bad, field, value)
        with pytest.raises(t.ContractSpecError):
            t.check_spxw_option(bad, "20261210")
    with pytest.raises(t.ContractSpecError):
        t.check_spxw_option(good, "20261211")


def rows():
    spec = [(5900, "P", -0.05), (5925, "P", -0.11), (5950, "P", -0.2), (6050, "C", 0.2),
            (6075, "C", 0.1), (6100, "C", 0.05)]
    return [t.ChainRow(k, r, 1.0, 1.2, d, 0.15) for k, r, d in spec]


def test_delta_pick_and_iron_condor_strikes():
    assert t.pick_by_delta(rows(), "P", 0.10).strike == 5925
    listed = [5900, 5925, 5950, 6050, 6075, 6100]
    s = t.iron_condor_strikes(rows(), listed, 0.10, 25)
    assert (s.long_put, s.short_put, s.short_call, s.long_call) == (5900, 5925, 6075, 6100)
    with pytest.raises(LookupError):
        t.iron_condor_strikes(rows(), listed, 0.10, 30)  # 5895 is not listed
    with pytest.raises(LookupError):
        t.pick_by_delta(rows(), "P", 0.35)  # nothing within max_miss
    with pytest.raises(LookupError):
        t.pick_by_delta([t.ChainRow(1, "P", 1, 1, math.nan, None)], "P", 0.1)


def test_condor_risk_arithmetic():
    s = t.CondorStrikes(5900, 5925, 6075, 6100)
    r = t.condor_risk(3.2, s, qty=2)
    assert r == {"max_profit": 640.0, "max_loss": 4360.0, "breakeven_low": 5921.8, "breakeven_high": 6078.2}
    with pytest.raises(ValueError):
        t.condor_risk(0, s)


def test_preclose_alerts_only_and_ordering():
    now = datetime(2026, 12, 10, 15, 40, tzinfo=ET)
    pos = [
        t.OptionPosition("SPX", "20261210", 5990, "P", -1, -0.4),
        t.OptionPosition("SPX", "20261210", 6200, "C", -1, 0.01),
        t.OptionPosition("SPX", "20261209", 5000, "P", -1, -0.01),
        t.OptionPosition("SPX", "20261210", 5900, "P", 1, -0.05),
    ]
    rep = t.evaluate_preclose(pos, 6000.0, now, 20.0)
    text = " | ".join(a.message for a in rep.alerts)
    assert rep.worst == "ALERT" and "10.0 pts" in text and "past expiry" in text
    assert "6200" not in text.split("expires today")[0]  # a far strike raises only the time warning
    assert t.evaluate_preclose([], 6000.0, now, 20.0).worst == "OK"
    assert t.evaluate_preclose(pos[1:2], 6000.0, now, 120.0).alerts == []


def test_chain_rows_and_positions_work_on_the_offline_demo():
    ib = DemoIB()
    out = t.chain_rows(ib, "20261211", [5975.0, 6000.0, 6025.0], batch=4)
    assert len(out) == 6 and all(r.delta is not None for r in out)
    ib.demo_positions = [SimpleNamespace(
        position=-1, contract=SimpleNamespace(secType="OPT", symbol="SPX", conId=7, strike=6000.0,
                                              right="C", lastTradeDateOrContractMonth="20261211"))]
    (p,) = t.option_positions(ib, "DUSYNTH01")
    assert p.quantity == -1 and p.strike == 6000.0
