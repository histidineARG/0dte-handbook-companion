"""Bounded Paper quote/Greeks queries, opt-in only. Never submits an order.

Pinned to ib_async 2.2.0. The outbound-message guard is defense in depth,
not a sandbox or proof of the broker's session identity/Read-Only setting.
"""

from __future__ import annotations

import asyncio
import math
from dataclasses import dataclass
from datetime import UTC, datetime
from importlib.metadata import version
from numbers import Real
from zoneinfo import ZoneInfo

DATA_TYPES = {1: "live", 2: "frozen", 3: "delayed", 4: "delayed-frozen"}
# Pinned legacy protocol: market subscription/cancellation, contract details,
# server time, market-data type, API handshake, option-chain definitions.
ALLOWED_MESSAGES = frozenset({1, 2, 9, 49, 59, 71, 78})


@dataclass(frozen=True)
class ReadOnlyConfig:
    enable_connection: bool = False
    paper_session_confirmed: bool = False
    api_read_only_confirmed: bool = False
    host: str = "127.0.0.1"
    port: int = 7497  # Setting only; never evidence of Paper identity.
    client_id: int = 18137  # Choose a spare nonzero ID; never auto-retry.
    requested_data_type: int = 3
    wait_seconds: float = 20.0
    request_timeout: float = 10.0
    total_timeout: float = 120.0
    max_options: int = 4

    def validate(self):
        if not all(
            x is True
            for x in (
                self.enable_connection,
                self.paper_session_confirmed,
                self.api_read_only_confirmed,
            )
        ):
            raise ValueError(
                "Explicit connection, Paper and broker Read-Only confirmations required"
            )
        if self.host not in {"127.0.0.1", "localhost"}:
            raise ValueError("Use loopback or an explicitly prepared local SSH tunnel")
        for n, lo, hi in (
            (self.port, 1, 65535),
            (self.client_id, 1, 2147483647),
            (self.max_options, 1, 4),
            (self.requested_data_type, 1, 4),
        ):
            if type(n) is not int or not lo <= n <= hi:
                raise ValueError("Invalid integer connection/request bound")
        for n, lo, hi in (
            (self.wait_seconds, 1, 120),
            (self.request_timeout, 1, 30),
            (self.total_timeout, 5, 300),
        ):
            if (
                isinstance(n, bool)
                or not isinstance(n, Real)
                or not math.isfinite(n)
                or not lo <= n <= hi
            ):
                raise ValueError("Invalid finite timeout bound")


def utc_now():
    return datetime.now(UTC).isoformat()


def number(value):
    if isinstance(value, bool) or not isinstance(value, Real):
        return None
    value = float(value)
    return value if math.isfinite(value) and abs(value) < 1e100 else None


def price(value):
    value = number(value)
    return value if value is not None and value >= 0 else None


def _contract_label(c):
    return {
        "symbol": c.symbol,
        "sec_type": c.secType,
        "expiry": c.lastTradeDateOrContractMonth or None,
        "strike": c.strike if c.secType == "OPT" else None,
        "right": c.right or None,
        "con_id": c.conId,
    }


class Recorder:
    """Last callback per field with local UTC receipt times, not exchange times."""

    def __init__(self):
        self.rows = {}
        self.error_codes = []
        self.outbound_message_ids = []

    def register(self, req_id, contract):
        self.rows[req_id] = {
            "contract": _contract_label(contract),
            "subscribed_at_utc": utc_now(),
            "observed_data_type": None,
            "data_type_received_at_utc": None,
            "prices": {},
            "model_greeks": None,
        }

    def market_type(self, req_id, data_type):
        if req_id in self.rows:
            self.rows[req_id].update(
                observed_data_type=data_type if data_type in DATA_TYPES else None,
                data_type_received_at_utc=utc_now(),
            )

    def price_tick(self, req_id, tick_type, value, size):
        names = {1: "bid", 2: "ask", 4: "last", 66: "bid", 67: "ask", 68: "last"}
        if req_id not in self.rows or tick_type not in names:
            return
        # Zero-size bid/ask are not treated as independent executable prices.
        valid = (
            None if names[tick_type] in {"bid", "ask"} and not size else price(value)
        )
        self.rows[req_id]["prices"][names[tick_type]] = {
            "value": valid,
            "tick_type": tick_type,
            "received_at_utc": utc_now(),
            "delayed_tick": tick_type in {66, 67, 68},
        }

    def greek_tick(
        self,
        req_id,
        tick_type,
        tick_attrib,
        iv,
        delta,
        opt_price,
        pv_dividend,
        gamma,
        vega,
        theta,
        und_price,
    ):
        if req_id not in self.rows or tick_type not in {13, 83}:
            return  # Bid/ask/last computations are never substituted for model fields.
        fields = {
            "iv": number(iv),
            "delta": number(delta),
            "gamma": number(gamma),
            "vega": number(vega),
            "theta": number(theta),
        }
        for name in ("iv", "gamma", "vega"):
            if fields[name] is not None and fields[name] < 0:
                fields[name] = None
        if fields["delta"] is not None and not -1 <= fields["delta"] <= 1:
            fields["delta"] = None
        self.rows[req_id]["model_greeks"] = {
            **fields,
            "option_price": price(opt_price),
            "underlying_price": price(und_price),
            "tick_type": tick_type,
            "tick_attrib": tick_attrib,
            "received_at_utc": utc_now(),
            "delayed_tick": tick_type == 83,
            "units": "raw broker fields; Theta convention not independently established",
        }

    def report_rows(self):
        result = []
        for raw in self.rows.values():
            row = {
                **raw,
                "data_type_label": DATA_TYPES.get(raw["observed_data_type"], "unknown"),
                "exact_delay_minutes": None,
            }
            prices = raw["prices"]
            bid, ask = (prices.get(k, {}).get("value") for k in ("bid", "ask"))
            row["valid_independent_bid_ask_pair"] = (
                bid is not None and ask is not None and ask > 0 and bid <= ask
            )
            g = raw["model_greeks"]
            row["complete_finite_model_fields"] = g is not None and all(
                g[k] is not None for k in ("iv", "delta", "gamma", "vega", "theta")
            )
            result.append(row)
        return result


def install_readonly_guards(ib, recorder):
    """Guard serialization before requests reach the socket; capture only our callbacks."""
    original_send = ib.client.send

    def guarded_send(*fields, **kw):
        if (
            not fields
            or type(fields[0]) is not int
            or fields[0] not in ALLOWED_MESSAGES
        ):
            raise PermissionError(
                "Outbound request is outside the read-only quote allowlist"
            )
        recorder.outbound_message_ids.append(fields[0])
        return original_send(*fields, **kw)

    ib.client.send = guarded_send
    original_request = ib.client.reqMktData

    def request(
        req_id, contract, generic_ticks, snapshot, regulatory_snapshot, options
    ):
        if (
            generic_ticks
            or snapshot is not False
            or regulatory_snapshot is not False
            or options
        ):
            raise PermissionError(
                "Only ordinary bounded streaming quotes are supported"
            )
        recorder.register(req_id, contract)
        return original_request(req_id, contract, generic_ticks, False, False, [])

    ib.client.reqMktData = request
    for name, callback in (
        ("marketDataType", recorder.market_type),
        ("priceSizeTick", recorder.price_tick),
        ("tickOptionComputation", recorder.greek_tick),
    ):
        original = getattr(ib.wrapper, name)

        def wrapped(*args, _original=original, _callback=callback):
            _callback(*args)
            return _original(*args)

        setattr(ib.wrapper, name, wrapped)

    def on_error(req_id, code, message, contract=None):
        # Never publish raw broker messages (they can contain account details).
        recorder.error_codes.append({"code": int(code), "received_at_utc": utc_now()})

    ib.errorEvent += on_error
    # 2.2.0 caches the quote fast-path and Decoder.wrap handlers at construction.
    # Rebuild bindings BEFORE connecting; merely replacing wrapper methods loses
    # price and market-data-type evidence while the library Ticker still updates.
    if ib.client.isConnected():
        raise RuntimeError("Install read-only guards before connecting")
    from ib_async.decoder import Decoder

    ib.client._priceSizeTick = ib.wrapper.priceSizeTick
    ib.client.decoder = Decoder(ib.wrapper, ib.client.serverVersion())


def _new_ib(recorder):
    if version("ib_async") != "2.2.0":
        raise RuntimeError("Use the reviewed ib_async==2.2.0 constraints")
    from ib_async import IB

    class QuoteOnlyIB(IB):
        async def reqPositionsAsync(self):
            # ib_async 2.2.0 unconditionally invokes this during connectAsync,
            # even with fetchFields=0. Do not make an account-position request.
            return []

    ib = QuoteOnlyIB()
    install_readonly_guards(ib, recorder)
    return ib


async def collect_readonly(config=ReadOnlyConfig()):
    """One bounded, explicitly enabled Paper observation; no retry/fallback/saving."""
    config.validate()  # Before library object creation or network access.
    from ib_async import Option, StartupFetch, Stock

    recorder = Recorder()
    ib = _new_ib(recorder)
    active = []
    result = {
        "synthetic": False,
        "started_at_utc": utc_now(),
        "requested_data_type": config.requested_data_type,
        "status": "starting",
        "server_time_utc": None,
        "option_selection": None,
        "cleanup_errors": 0,
    }

    async def bounded(awaitable):
        return await asyncio.wait_for(awaitable, config.request_timeout)

    def subscribe(c):
        ib.reqMktData(c, genericTickList="", snapshot=False, regulatorySnapshot=False)
        active.append(c)

    async def session():
        await ib.connectAsync(
            config.host,
            config.port,
            clientId=config.client_id,
            timeout=config.request_timeout,
            readonly=True,
            fetchFields=StartupFetch(0),
            raiseSyncErrors=True,
        )
        accounts = (
            ib.managedAccounts()
        )  # Cached handshake metadata, never printed/exported.
        if not accounts or any(not a.startswith(("DU", "DF")) for a in accounts):
            raise PermissionError("Paper-only session consistency check failed")
        # Prefixes are additional consistency checks, not proof of broker-side settings.
        result["server_time_utc"] = (
            await bounded(ib.reqCurrentTimeAsync())
        ).isoformat()
        ib.reqMarketDataType(config.requested_data_type)
        stock = Stock("SPY", "SMART", "USD")
        qualified = await bounded(ib.qualifyContractsAsync(stock))
        if len(qualified) != 1 or qualified[0] is None or stock.conId <= 0:
            result["status"] = "underlying_not_qualified"
            return
        subscribe(stock)
        await asyncio.sleep(config.wait_seconds)
        row = recorder.report_rows()[0]
        quotes = row["prices"]
        reference = quotes.get("last", {}).get("value")
        if reference is None and row["valid_independent_bid_ask_pair"]:
            reference = sum(quotes[k]["value"] for k in ("bid", "ask")) / 2
        if reference is None or reference <= 0:
            result["status"] = "underlying_price_missing_no_option_selection"
            return
        chains = await bounded(
            ib.reqSecDefOptParamsAsync("SPY", "", "STK", stock.conId)
        )
        chains = [
            c
            for c in chains
            if c.exchange == "SMART"
            and c.tradingClass == "SPY"
            and c.multiplier == "100"
        ]
        if len(chains) != 1:
            result["status"] = "chain_missing_or_ambiguous"
            return
        chain = chains[0]
        today = datetime.now(ZoneInfo("America/New_York")).strftime("%Y%m%d")
        expiries = sorted(e for e in chain.expirations if len(e) == 8 and e >= today)
        strikes = sorted(
            (k for k in chain.strikes if number(k) is not None and k > 0),
            key=lambda k: (abs(k - reference), k),
        )[:2]
        if not expiries or not strikes:
            result["status"] = "no_listed_expiry_or_strike"
            return
        expiry = expiries[0]
        result["option_selection"] = {
            "expiry": expiry,
            "reference_price": reference,
            "zero_dte": expiry == today,
            "note": "Nearest available strikes to a possibly delayed/stale reference; not an ATM or executable-price claim",
        }
        candidates = [
            Option(
                "SPY",
                expiry,
                k,
                right,
                "SMART",
                multiplier="100",
                currency="USD",
                tradingClass="SPY",
            )
            for k in strikes
            for right in ("C", "P")
        ][: config.max_options]
        for option in candidates:
            qualified = await bounded(ib.qualifyContractsAsync(option))
            if len(qualified) == 1 and qualified[0] is not None and option.conId > 0:
                subscribe(option)
        await asyncio.sleep(config.wait_seconds)
        result["status"] = "bounded_observation_complete_missing_fields_allowed"

    try:
        await asyncio.wait_for(session(), config.total_timeout)
    except Exception as exc:  # noqa: BLE001 - sanitize broker errors at public output boundary
        result["status"] = (
            "stopped_" + type(exc).__name__
        )  # No raw message/account leakage.
    finally:
        for c in reversed(active):
            try:
                ib.cancelMktData(
                    c
                )  # Cancels this notebook's data stream, never an order.
            except Exception:  # noqa: BLE001 - continue cleanup for every owned subscription
                result["cleanup_errors"] += 1
        ib.disconnect()
    result.update(
        finished_at_utc=utc_now(),
        rows=recorder.report_rows(),
        errors=recorder.error_codes,
        outbound_message_ids=recorder.outbound_message_ids,
    )
    return result


def synthetic_observation():
    """Deterministic fictional schema example, never an automatic connection fallback."""
    return {
        "synthetic": True,
        "status": "OFFLINE SYNTHETIC SCHEMA EXAMPLE",
        "requested_data_type": 3,
        "exact_delay_minutes": None,
        "note": "Fictional values; no API calls. Receipt time never establishes quote age.",
        "rows": [
            {
                "contract": {
                    "symbol": "SPY",
                    "sec_type": "OPT",
                    "expiry": "20991231",
                    "strike": 100,
                    "right": "C",
                    "con_id": 0,
                },
                "observed_data_type": 3,
                "data_type_label": "delayed",
                "model_greeks": {
                    "iv": 0.2,
                    "delta": 0.5,
                    "gamma": 0.04,
                    "vega": 0.1,
                    "theta": -0.03,
                    "tick_type": 83,
                },
                "prices": {},
                "valid_independent_bid_ask_pair": False,
                "complete_finite_model_fields": True,
            }
        ],
        "outbound_message_ids": [],
    }
