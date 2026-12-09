import asyncio
import json
from types import SimpleNamespace as NS

import pytest

from handbook_ibkr import readonly_lab as lab


def configured(**overrides):
    return lab.ReadOnlyConfig(
        **{
            "enable_connection": True,
            "paper_session_confirmed": True,
            "api_read_only_confirmed": True,
            "wait_seconds": 1,
            **overrides,
        }
    )


def test_default_never_constructs_ib(monkeypatch):
    monkeypatch.setattr(
        lab, "_new_ib", lambda _: pytest.fail("IB constructed without consent")
    )
    with pytest.raises(ValueError):
        asyncio.run(lab.collect_readonly())
    assert lab.synthetic_observation()["outbound_message_ids"] == []


@pytest.mark.parametrize(
    "changes",
    [
        {"client_id": 0},
        {"client_id": True},
        {"host": "100.1.2.3"},
        {"port": 0},
        {"requested_data_type": 5},
        {"max_options": 5},
        {"wait_seconds": float("nan")},
        {"api_read_only_confirmed": False},
        {"paper_session_confirmed": False},
    ],
)
def test_invalid_config(changes):
    with pytest.raises(ValueError):
        configured(**changes).validate()


def test_quote_and_greek_evidence_are_independent():
    r = lab.Recorder()
    c = NS(
        symbol="SPY",
        secType="OPT",
        lastTradeDateOrContractMonth="20991231",
        strike=100,
        right="C",
        conId=123,
    )
    r.register(1, c)
    r.greek_tick(1, 83, 0, 0.2, 0.5, 1.2, 0, 0.04, 0.1, -0.03, 100)
    row = r.report_rows()[0]
    assert row["observed_data_type"] is None and row["data_type_label"] == "unknown"
    assert row["model_greeks"]["delayed_tick"] is True
    assert row["complete_finite_model_fields"] is True
    assert row["valid_independent_bid_ask_pair"] is False
    assert row["exact_delay_minutes"] is None
    r.market_type(1, 3)
    r.price_tick(1, 66, -1, 0)
    r.price_tick(1, 67, 1.3, 1)
    assert r.report_rows()[0]["valid_independent_bid_ask_pair"] is False
    r.price_tick(1, 66, 1.2, 1)
    assert r.report_rows()[0]["valid_independent_bid_ask_pair"] is True
    r.price_tick(1, 66, 1.4, 1)
    assert r.report_rows()[0]["valid_independent_bid_ask_pair"] is False
    r.greek_tick(1, 83, 0, -1, -2, -1, 0, float("nan"), 1e308, -0.03, 100)
    assert r.report_rows()[0]["complete_finite_model_fields"] is False
    json.dumps(r.report_rows(), allow_nan=False)


class Event:
    def __iadd__(self, f):
        self.handler = f
        return self


def test_outbound_allowlist_blocks_orders_accounts_and_paid_snapshots():
    sent = []
    client = NS(
        send=lambda *a, **k: sent.append(a[0]),
        reqMktData=lambda *a: None,
        isConnected=lambda: False,
        serverVersion=lambda: 0,
    )
    wrapper = NS(
        **{
            n: lambda *a: None
            for n in ["marketDataType", "priceSizeTick", "tickOptionComputation"]
        }
    )
    ib = NS(client=client, wrapper=wrapper, errorEvent=Event())
    r = lab.Recorder()
    lab.install_readonly_guards(ib, r)
    for message_id in range(100):
        if message_id in lab.ALLOWED_MESSAGES:
            client.send(message_id)
        else:
            with pytest.raises(PermissionError):
                client.send(message_id)
    assert set(sent) == lab.ALLOWED_MESSAGES
    # IDs: 3 placeOrder, 4 cancelOrder, 58 global cancel, 61 positions,
    # 6 account updates, 5 open orders. All must be absent from outbound traffic.
    assert not {3, 4, 58, 61, 6, 5} & set(sent)
    with pytest.raises(PermissionError):
        client.reqMktData(1, None, "", False, True, [])
    assert r.rows == {}
    ib.errorEvent.handler(1, 354, "sensitive raw account message")
    assert "sensitive" not in json.dumps(r.error_codes)


def test_real_ib_startup_skips_position_and_account_requests(monkeypatch):
    async def run():
        from ib_async import LimitOrder, StartupFetch, Stock
        from ib_async.client import Client

        sent = []
        monkeypatch.setattr(Client, "send", lambda self, *a, **kw: sent.append(a[0]))
        r = lab.Recorder()
        ib = lab._new_ib(r)

        async def connected(*args):
            ib.client.startApi()

        monkeypatch.setattr(ib.client, "connectAsync", connected)
        monkeypatch.setattr(ib.client, "getAccounts", lambda: [("DU" + "1" * 6)])
        monkeypatch.setattr(ib.client, "isReady", lambda: True)
        monkeypatch.setattr(ib.client, "isConnected", lambda: True)
        await ib.connectAsync(
            clientId=18137, readonly=True, fetchFields=StartupFetch(0)
        )
        assert sent == [71]  # No positions/orders/account/execution synchronization.
        with pytest.raises(PermissionError):
            ib.client.placeOrder(
                1, Stock("SPY", "SMART", "USD"), LimitOrder("BUY", 1, 1)
            )
        assert sent == [71]
        ib.disconnect()

    asyncio.run(run())


class FakeIB:
    def __init__(
        self, recorder, accounts=None, fail_options=False, missing_stock=False
    ):
        self.r = recorder
        self.accounts = [("DU" + "1" * 6)] if accounts is None else accounts
        self.fail_options, self.missing_stock = fail_options, missing_stock
        self.cancelled, self.subscribed, self.disconnected = [], [], False
        self.connection = None

    async def connectAsync(self, *args, **kwargs):
        self.connection = kwargs

    def managedAccounts(self):
        return self.accounts

    async def reqCurrentTimeAsync(self):
        return lab.datetime(2026, 12, 9, tzinfo=lab.UTC)

    def reqMarketDataType(self, n):
        assert n == 3

    async def qualifyContractsAsync(self, c):
        c.conId = len(self.subscribed) + 100
        return [c]

    def reqMktData(self, c, **kwargs):
        assert kwargs == {
            "genericTickList": "",
            "snapshot": False,
            "regulatorySnapshot": False,
        }
        if self.fail_options and c.secType == "OPT":
            raise RuntimeError("failure with private detail")
        req_id = len(self.subscribed) + 1
        self.subscribed.append(c)
        self.r.register(req_id, c)
        self.r.market_type(req_id, 3)
        if c.secType == "STK" and not self.missing_stock:
            self.r.price_tick(req_id, 68, 100, 1)
        if c.secType == "OPT":
            self.r.greek_tick(
                req_id,
                83,
                0,
                0.2,
                0.5 if c.right == "C" else -0.5,
                2,
                0,
                0.04,
                0.1,
                -0.03,
                100,
            )

    async def reqSecDefOptParamsAsync(self, *args):
        return [
            NS(
                exchange="SMART",
                tradingClass="SPY",
                multiplier="100",
                expirations={"20991231"},
                strikes={95, 100, 105},
            )
        ]

    def cancelMktData(self, c):
        self.cancelled.append(c)

    def disconnect(self):
        self.disconnected = True


@pytest.mark.parametrize(
    "case", ["complete", "missing_stock", "fail_options", "live", "empty"]
)
def test_bounded_flow_cleanup_no_synthetic_fallback_or_identifier_export(
    monkeypatch, case
):
    fake = None

    def factory(r):
        nonlocal fake
        fake = FakeIB(
            r,
            accounts={"live": [("U" + "1" * 6)], "empty": []}.get(case),
            fail_options=case == "fail_options",
            missing_stock=case == "missing_stock",
        )
        return fake

    monkeypatch.setattr(lab, "_new_ib", factory)

    async def no_wait(seconds):
        pass

    monkeypatch.setattr(lab.asyncio, "sleep", no_wait)
    out = asyncio.run(lab.collect_readonly(configured()))
    assert fake.disconnected
    assert fake.cancelled == list(reversed(fake.subscribed))
    assert out["synthetic"] is False
    assert ("U" + "1" * 6) not in json.dumps(out) and (
        "DU" + "1" * 6
    ) not in json.dumps(out)
    assert (
        fake.connection["readonly"] is True
        and fake.connection["fetchFields"].value == 0
    )
    assert len(out["rows"]) <= 5
    if case == "complete":
        assert len(out["rows"]) == 5
        assert out["option_selection"]["zero_dte"] is False
        assert all(not row["valid_independent_bid_ask_pair"] for row in out["rows"])
    if case == "missing_stock":
        assert len(out["rows"]) == 1 and out["option_selection"] is None
    if case in {"live", "empty"}:
        assert out["status"] == "stopped_PermissionError" and out["rows"] == []


def test_timeout_cancels_owned_subscriptions(monkeypatch):
    fake = None

    def factory(r):
        nonlocal fake
        fake = FakeIB(r)
        return fake

    monkeypatch.setattr(lab, "_new_ib", factory)

    async def expire(awaitable, timeout):
        if timeout == 120:
            return await awaitable
        # Fail a chain request after the stock stream has started.
        if fake and fake.subscribed:
            awaitable.close()
            raise TimeoutError
        return await awaitable

    monkeypatch.setattr(lab.asyncio, "wait_for", expire)

    async def no_wait(seconds):
        pass

    monkeypatch.setattr(lab.asyncio, "sleep", no_wait)
    out = asyncio.run(lab.collect_readonly(configured()))
    assert out["status"] == "stopped_TimeoutError"
    assert fake.cancelled == fake.subscribed and fake.disconnected


def test_cancelled_task_still_cleans_up(monkeypatch):
    fake = None

    def factory(r):
        nonlocal fake
        fake = FakeIB(r)

        async def cancelled(*args):
            raise asyncio.CancelledError

        fake.reqSecDefOptParamsAsync = cancelled
        return fake

    monkeypatch.setattr(lab, "_new_ib", factory)

    async def no_wait(seconds):
        pass

    monkeypatch.setattr(lab.asyncio, "sleep", no_wait)
    with pytest.raises(asyncio.CancelledError):
        asyncio.run(lab.collect_readonly(configured()))
    assert fake.disconnected and fake.cancelled == fake.subscribed


def test_unreviewed_library_version_fails_closed(monkeypatch):
    monkeypatch.setattr(lab, "version", lambda _: "3.1.0")
    with pytest.raises(RuntimeError, match="2.2.0"):
        lab._new_ib(lab.Recorder())


def test_ibc_template_is_paper_readonly_and_credential_free():
    from configparser import ConfigParser
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    config = ConfigParser()
    config.read_string(
        "[ibc]\n" + (root / "examples/setup/ibc-paper-readonly.ini.example").read_text()
    )
    c = config["ibc"]
    assert c["TradingMode"] == "paper" and c["ReadOnlyApi"] == "yes"
    assert c["IbLoginId"] == "" and c["IbPassword"] == ""
    assert c["ReadOnlyLogin"] == "no"
    assert c["CommandServerPort"] == "0"
    assert c["ExistingSessionDetectedAction"] == "secondary"
    assert c["OverrideTwsApiPort"] == ""


def test_decoded_callbacks_and_price_fast_path_reach_recorder(monkeypatch):
    async def run():
        from ib_async import Stock
        from ib_async.client import Client

        monkeypatch.setattr(Client, "send", lambda *args, **kwargs: None)
        r = lab.Recorder()
        ib = lab._new_ib(r)
        monkeypatch.setattr(ib.client, "isReady", lambda: True)
        c = Stock("SPY", "SMART", "USD", conId=123)
        ib.reqMktData(c, "", False, False)
        req_id = next(iter(r.rows))
        # Exercise the real cached decoder handler, not wrapper methods directly.
        ib.client.decoder.interpret(["58", "1", str(req_id), "3"])
        # Exercise the actual Client's cached price fast-path.
        ib.client._priceSizeTick(req_id, 66, 99, 1)
        ib.client._priceSizeTick(req_id, 67, 101, 1)
        ib.client.decoder.interpret(
            [
                "21",
                str(req_id),
                "83",
                "0",
                ".2",
                ".5",
                "2",
                "0",
                ".04",
                ".1",
                "-.03",
                "100",
            ]
        )
        row = r.report_rows()[0]
        assert row["observed_data_type"] == 3
        assert row["valid_independent_bid_ask_pair"] is True
        assert row["complete_finite_model_fields"] is True
        assert row["model_greeks"]["tick_type"] == 83
        assert ib.ticker(c).bid == row["prices"]["bid"]["value"]
        assert ib.ticker(c).modelGreeks.delta == row["model_greeks"]["delta"]
        ib.disconnect()

    asyncio.run(run())
