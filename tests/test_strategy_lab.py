import math

import pytest

from handbook_ibkr.payoff import PayoffLeg
from handbook_ibkr.strategy_lab import Example, examples, order_preview


@pytest.mark.parametrize(
    ("name", "profit", "loss", "roots"),
    [
        ("covered_call", 700, 9800, [98]),
        ("short_put", 200, 9300, [93]),
        ("iron_condor", 200, 300, [93, 107]),
        ("iron_butterfly", 600, 400, [94, 106]),
    ],
)
def test_exact_terminal_economics(name, profit, loss, roots):
    ex = examples()[name]
    summary = ex.summary()
    assert summary["max_profit_usd"] == pytest.approx(profit)
    assert summary["max_loss_usd"] == pytest.approx(loss)
    assert summary["breakevens"] == pytest.approx(roots)
    for root in roots:
        assert ex.pnl(root) == pytest.approx(0)
    # Independent formulas, including both tails and strike boundaries.
    for s in [0, 50, 90, 93, 94, 95, 98, 100, 105, 106, 107, 110, 150, 1e6]:
        expected = {
            "covered_call": 100 * (min(s, 105) - 100 + 2),
            "short_put": 100 * (2 - max(95 - s, 0)),
            "iron_condor": 100 * (2 - min(max(95 - s, 0), 5) - min(max(s - 105, 0), 5)),
            "iron_butterfly": 100 * (6 - min(abs(s - 100), 10)),
        }[name]
        assert ex.pnl(s) == pytest.approx(expected)


def test_global_tail_is_not_grid_bound_and_costs_shift_break_even():
    naked_call = Example("naked", (PayoffLeg("C", 100, -1, 2),))
    assert naked_call.summary()["unbounded_loss"]
    assert naked_call.summary()["max_loss_usd"] is None
    assert naked_call.summary()["breakevens"] == [102]
    long_stock = Example("stock", (PayoffLeg("STK", 0, 100, 100, 1),))
    assert long_stock.summary()["unbounded_profit"]
    paid = Example("costs", examples()["iron_condor"].legs, 20)
    assert paid.summary()["breakevens"] == pytest.approx([93.2, 106.8])
    assert paid.summary()["max_loss_usd"] == pytest.approx(320)


def test_flat_zero_intervals_and_zero_domain_boundary():
    free_call = Example("free", (PayoffLeg("C", 100, 1, 0),))
    assert free_call.summary()["zero_pnl_intervals"] == [[0, 100]]
    assert free_call.summary()["breakevens"] == []
    zero_stock = Example("zero", (PayoffLeg("STK", 0, 1, 0, 1),))
    assert zero_stock.summary()["breakevens"] == [0]


@pytest.mark.parametrize("value", [-1, math.inf, math.nan])
def test_invalid_price_rejected(value):
    with pytest.raises(ValueError):
        examples()["short_put"].pnl(value)


def test_invalid_stock_multiplier_and_costs():
    with pytest.raises(ValueError):
        Example("bad", (PayoffLeg("STK", 0, 100, 100),))
    with pytest.raises(ValueError):
        Example("bad", examples()["short_put"].legs, -1)


@pytest.mark.parametrize("name", ["iron_condor", "iron_butterfly"])
def test_same_bag_credit_and_closing_debit_economics(name):
    preview = order_preview(name)
    credit = 2 if name == "iron_condor" else 6
    assert preview["entry"]["limit"] == -credit
    tp = preview["exit_take_profit"]["limit"]
    stop = preview["exit_stop_trigger_example"]["trigger"]
    assert (credit + tp) * 100 == pytest.approx(credit * 50)
    assert (credit + stop) * 100 == pytest.approx(-credit * 50)
    assert preview["entry"]["action"] == "BUY BAG"
    assert preview["exit_take_profit"]["action"] == "SELL SAME BAG"
    assert not preview["transmit"] and not preview["executable"] and not preview["connected"]
    assert preview["qualified_contract_ids"] is None and preview["account"] is None


@pytest.mark.parametrize("name", ["covered_call", "short_put"])
def test_single_short_closes_by_buying_positive_price(name):
    preview = order_preview(name)
    assert preview["entry"]["limit"] == 2
    assert preview["exit_take_profit"]["action"] == "BUY TO CLOSE"
    assert preview["exit_take_profit"]["limit"] == 1
    assert preview["exit_stop_trigger_example"]["trigger"] == 3


@pytest.mark.parametrize(
    "notebook_name", ["00_common_combos_payoff_orders.ipynb", "01_portfolio_theta_beta_delta.ipynb"]
)
def test_common_notebook_executes_without_broker(monkeypatch, notebook_name):
    import contextlib
    import io
    import json
    from pathlib import Path

    import ib_async
    import matplotlib

    matplotlib.use("Agg", force=True)

    def forbidden(*args, **kwargs):
        raise AssertionError("offline notebook attempted broker access")

    import socket

    monkeypatch.setattr(ib_async.IB, "__init__", forbidden)
    monkeypatch.setattr(socket, "create_connection", forbidden)
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    for method in ("connect", "placeOrder", "cancelOrder", "qualifyContracts", "whatIfOrder", "reqMktData"):
        monkeypatch.setattr(ib_async.IB, method, forbidden)
    root = Path(__file__).resolve().parents[1]
    monkeypatch.chdir(root / "notebooks/strategies")
    notebook = json.loads((root / "notebooks/strategies" / notebook_name).read_text())
    namespace = {}
    with contextlib.redirect_stdout(io.StringIO()):
        for i, cell in enumerate(notebook["cells"]):
            if cell["cell_type"] == "code":
                exec(compile("".join(cell["source"]), f"lab-cell-{i}", "exec"), namespace)
    if notebook_name.startswith("01_"):
        assert namespace["result"]["theta_usd_per_calendar_model_day"] == pytest.approx(56)
        return
    assert len(namespace["ENTRIES"]) == 4
    assert all(not x.transmit for x in namespace["ENTRIES"].values())
    assert all(not x.transmit for x in namespace["TAKE_PROFITS"].values())
    assert namespace["buy_write"].comboLegs[0].ratio == 100
    assert namespace["buy_write"].comboLegs[1].ratio == 1
    assert all(x.conId == 0 for x in namespace["buy_write"].comboLegs)
    assert all(
        not c.get("outputs", []) and c.get("execution_count") is None
        for c in notebook["cells"]
        if c["cell_type"] == "code"
    )


def test_edited_quantities_and_long_single_option_drafts():
    doubled = Example(
        "two_lot",
        tuple(
            PayoffLeg(leg.kind, leg.strike, leg.qty * 2, leg.entry, leg.multiplier)
            for leg in examples()["iron_condor"].legs
        ),
    )
    preview = order_preview("two_lot", doubled)
    assert [x["ratio"] for x in preview["legs"]] == [2, 2, 2, 2]
    assert preview["entry"]["limit"] == -4
    assert -preview["entry"]["limit"] * 100 * preview["quantity"] == 400
    long = Example("long", (PayoffLeg("P", 100, 2, 3),))
    fields = order_preview("long", long)
    assert fields["entry"] == {"type": "LMT", "action": "BUY PUT", "limit": 3}
    assert fields["quantity"] == 2
    assert fields["exit_take_profit"]["action"] == "SELL TO CLOSE"
    assert fields["exit_stop_trigger_example"]["trigger"] == 1.5
    stock = order_preview("covered_call")["legs"][0]
    assert stock["existing_position"] is True


def test_edited_notebook_entries_preserve_two_lot_and_long_sign(monkeypatch):
    import json
    from pathlib import Path

    import ib_async

    n = json.loads(
        (Path(__file__).parents[1] / "notebooks/strategies/00_common_combos_payoff_orders.ipynb").read_text()
    )

    def forbidden(*args, **kwargs):
        raise AssertionError("No broker construction allowed")

    monkeypatch.setattr(ib_async.IB, "__init__", forbidden)
    ex = Example(
        "two_lot",
        tuple(
            PayoffLeg(leg.kind, leg.strike, leg.qty * 2, leg.entry, leg.multiplier)
            for leg in examples()["iron_condor"].legs
        ),
    )
    long = Example("long", (PayoffLeg("P", 100, 2, 3),))
    namespace = {k: getattr(ib_async, k) for k in ["Option", "Stock", "Bag", "ComboLeg", "LimitOrder"]}
    namespace.update(EXAMPLES={"two_lot": ex, "long": long}, order_preview=order_preview)
    exec("".join(n["cells"][5]["source"]), namespace)
    assert [leg.ratio for leg in namespace["CONTRACTS"]["two_lot"].comboLegs] == [2, 2, 2, 2]
    assert namespace["ENTRIES"]["two_lot"].lmtPrice == -4
    assert namespace["ENTRIES"]["long"].action == "BUY"
    assert namespace["ENTRIES"]["long"].totalQuantity == 2
    assert namespace["ENTRIES"]["long"].lmtPrice == 3


def test_credit_exit_preview_rejects_debit_or_mixed_multiplier_combos():
    debit = Example("debit", (PayoffLeg("C", 100, 1, 3), PayoffLeg("C", 105, -1, 1)))
    with pytest.raises(ValueError, match="net credit"):
        order_preview("debit", debit)
    mixed = Example("mixed", (PayoffLeg("P", 90, 1, 0.5, 10), PayoffLeg("P", 95, -1, 1.5, 100)))
    with pytest.raises(ValueError, match="matching option multipliers"):
        order_preview("mixed", mixed)
