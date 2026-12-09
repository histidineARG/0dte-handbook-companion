import json
from pathlib import Path

import pytest

from handbook_ibkr.exposure_lab import summarize

ROWS = json.loads(
    (Path(__file__).parents[1] / "examples/exposure_lab_output/synthetic_positions.json").read_text()
)


def test_signed_portfolio_and_benchmark_units():
    r = summarize(ROWS, 700, 100000)
    assert r["beta_dollar_delta"] == pytest.approx(19600)
    assert r["spy_equivalent_delta"] == pytest.approx(28)
    assert r["pnl_spy_up_1pct_local"] == pytest.approx(196)
    assert r["theta_usd_per_calendar_model_day"] == pytest.approx(56)
    assert r["by_strategy"]["Iron butterfly"]["beta_dollar_delta"] == pytest.approx(0)
    assert r["by_strategy"]["Covered call"]["beta_dollar_delta"] == pytest.approx(15600)


def test_reverse_positions_reverses_net_not_gross():
    a = summarize(ROWS, 700, 100000)
    b = summarize([dict(x, quantity=-x["quantity"]) for x in ROWS], 700, 100000)
    assert b["beta_dollar_delta"] == pytest.approx(-a["beta_dollar_delta"])
    assert b["theta_usd_per_calendar_model_day"] == pytest.approx(-a["theta_usd_per_calendar_model_day"])
    assert b["gross_beta_dollar_delta"] == pytest.approx(a["gross_beta_dollar_delta"])


def test_missing_beta_and_mixed_time_basis_rejected():
    bad = dict(ROWS[0])
    bad.pop("beta")
    with pytest.raises(ValueError):
        summarize([bad], 700, 100000)
    with pytest.raises(ValueError):
        summarize([dict(ROWS[0], theta_basis="business_day")], 700, 100000)
    with pytest.raises(ValueError):
        summarize([dict(ROWS[0], delta=float("nan"))], 700, 100000)


def test_negative_beta_and_price_ratio():
    r = summarize([dict(ROWS[0], beta=-1)], 100, 100000)
    assert r["spy_equivalent_delta"] == pytest.approx(-200)


@pytest.mark.parametrize(
    "field,value",
    [("quantity", True), ("delta", 35), ("strategy", None), ("label", ""), ("snapshot_id", None)],
)
def test_explicit_input_contract_rejects_ambiguous_units(field, value):
    with pytest.raises(ValueError):
        summarize([dict(ROWS[1], **{field: value})], 700, 100000)


def test_stock_units_and_same_underlying_snapshot_consistency():
    for field, value in [("multiplier", 100), ("delta", 0.5), ("theta", 1)]:
        with pytest.raises(ValueError):
            summarize([dict(ROWS[0], **{field: value})], 700, 100000)
    with pytest.raises(ValueError):
        summarize([ROWS[0], dict(ROWS[1], underlying_price=201)], 700, 100000)
    with pytest.raises(ValueError):
        summarize([ROWS[0], dict(ROWS[1], snapshot_id="other")], 700, 100000)


def test_numpy_real_quantities_and_positive_option_theta():
    import numpy as np

    result = summarize([dict(ROWS[1], quantity=np.int64(-1), theta=0.1)], 700, 100000)
    assert result["theta_usd_per_calendar_model_day"] == pytest.approx(-10)
    json.dumps(result)
