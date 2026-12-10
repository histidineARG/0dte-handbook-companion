"""Offline demo backend for the Chapter 16 notebooks and scripts.

When no TWS/Gateway is reachable, notebooks fall back to ``DemoIB``: a tiny stand-in for
ib_async.IB that returns SYNTHETIC quotes (Black-Scholes on a flat-ish vol), chains and account
values so every cell still runs. Nothing it returns is market data. It never talks to the network. The account code it reports
is a placeholder and is not a real account.
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta
from types import SimpleNamespace

from .clock import ET
from .greeks import bs

SPOTS = {"SPX": 6000.0, "XSP": 600.0, "SPY": 600.0, "QQQ": 520.0, "IWM": 230.0, "VIX1D": 12.0,
         "VIX": 16.0}
CLASSES = {"SPX": ["SPX", "SPXW"], "XSP": ["XSP"], "SPY": ["SPY"], "QQQ": ["QQQ"], "IWM": ["IWM"]}
STEPS = {"SPX": 5.0}


class _Event:
    def __init__(self):
        self.handlers = []

    def __iadd__(self, h):
        self.handlers.append(h)
        return self


class DemoIB:
    SYNTHETIC = True

    def __init__(self, spot: float = 6000.0, iv: float = 0.15, nav: float = 250_000.0,
                 cash: float = 150_000.0, today=None):
        from .clock import is_trading_day

        d = today or datetime.now(ET).date()
        while not is_trading_day(d):  # same session market_time_for_demo() uses
            d += timedelta(days=1)
        self.today = d
        self.spots = dict(SPOTS)
        self.spots["SPX"] = spot
        self.spots["SPY"] = self.spots["XSP"] = spot / 10
        self.iv, self.nav, self.cash = iv, nav, cash
        self.errorEvent, self.disconnectedEvent = _Event(), _Event()
        self._con = 900000
        self.placed: list = []
        self.demo_positions: list = []

    # connection
    def isConnected(self):
        return True

    def disconnect(self):
        pass

    def managedAccounts(self):
        return ["DUSYNTH01"]

    def reqMarketDataType(self, t):
        pass

    def reqCurrentTime(self):
        return datetime.now(ET)

    def sleep(self, s):
        pass

    # contracts
    def qualifyContracts(self, *cs):
        for c in cs:
            if not getattr(c, "conId", 0):
                self._con += 1
                c.conId = self._con
        return list(cs)

    def reqSecDefOptParams(self, sym, exch, sectype, conid):
        from .clock import is_trading_day

        today = self.today
        days = [today + timedelta(days=i) for i in range(0, 60)]
        exps = [d.strftime("%Y%m%d") for d in days if is_trading_day(d)]
        spot = self.spots.get(sym, 100.0)
        step = STEPS.get(sym, 1.0)
        n = int(spot * 0.12 / step)
        strikes = [round(spot - n * step + i * step, 2) for i in range(2 * n + 1)]
        out = []
        for tc in CLASSES.get(sym, [sym]):
            ex = exps[14:15] if (sym == "SPX" and tc == "SPX") else exps
            out.append(SimpleNamespace(tradingClass=tc, exchange="SMART", expirations=ex,
                                       strikes=strikes))
        return out

    # market data (synthetic)
    def _t_years(self, expiry: str) -> float:
        d = (datetime.strptime(expiry, "%Y%m%d").date() - self.today).days
        return max(1.0, 1.0 + d * 252 / 365) / 252.0

    def _vol(self, spot: float, strike: float) -> float:
        return self.iv * (1.0 + 1.5 * max(0.0, (spot - strike) / spot) * 10 * 0.1)

    def reqTickers(self, *cs):
        out = []
        for c in cs:
            spot = self.spots.get(c.symbol, 100.0)
            if c.secType in ("IND", "STK"):
                out.append(SimpleNamespace(contract=c, bid=math.nan if c.secType == "IND" else spot - 0.01,
                                           ask=math.nan if c.secType == "IND" else spot + 0.01,
                                           last=spot, close=spot, marketPrice=lambda px=spot: px))
                continue
            vol = self._vol(spot, c.strike)
            g = bs(spot, c.strike, self._t_years(c.lastTradeDateOrContractMonth), vol, c.right)
            m = max(g.price, 0.03 if spot < 1000 else 0.10)
            half = max(0.01 if spot < 1000 else 0.05, round(m * 0.015, 2))
            greeks = SimpleNamespace(delta=g.delta, gamma=g.gamma, theta=g.theta, vega=g.vega,
                                     impliedVol=vol, undPrice=spot)
            out.append(SimpleNamespace(contract=c, bid=round(max(m - half, 0.0), 2),
                                       ask=round(m + half, 2), last=m, modelGreeks=greeks))
        return out

    # account
    def accountSummary(self, account=""):
        vals = {"NetLiquidation": self.nav, "TotalCashValue": self.cash,
                "AvailableFunds": self.cash, "BuyingPower": self.cash * 2}
        return [SimpleNamespace(tag=k, value=str(v), currency="USD") for k, v in vals.items()]

    def portfolio(self, account=""):
        return list(self.demo_positions)

    def positions(self, account=""):
        return list(self.demo_positions)

    def reqPnL(self, account):
        return SimpleNamespace(realizedPnL=0.0, unrealizedPnL=0.0)

    def cancelPnL(self, account):
        pass

    def reqAllOpenOrders(self):
        return []

    def openTrades(self):
        return []

    # orders: the demo never sends anything anywhere
    def whatIfOrder(self, contract, order):
        legs = getattr(contract, "comboLegs", None) or []
        margin = 2_000.0 * order.totalQuantity * max(1, len(legs))
        if getattr(contract, "secType", "") == "STK":
            margin = order.totalQuantity * getattr(order, "lmtPrice", 0.0) * 0.25
        return SimpleNamespace(initMarginChange=f"{margin:.2f}", maintMarginChange=f"{margin:.2f}",
                               equityWithLoanChange="0", commission=0.65 * max(1, len(legs)),
                               warningText="SYNTHETIC demo margin, not from IB")

    def placeOrder(self, contract, order):
        status = SimpleNamespace(status="Filled", filled=order.totalQuantity,
                                 avgFillPrice=getattr(order, "lmtPrice", 0.0))
        t = SimpleNamespace(contract=contract, order=order, orderStatus=status)
        self.placed.append(t)
        return t

    def cancelOrder(self, order):
        pass

    def oneCancelsAll(self, orders, ocaGroup, ocaType):
        for o in orders:
            o.ocaGroup, o.ocaType = ocaGroup, ocaType
        return orders
