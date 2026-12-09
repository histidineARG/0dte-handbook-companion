# Limited Paper read-only check — December 9, 2026

The tested helper connected to a user-confirmed Paper TWS session using the pinned `ib_async 2.2.0`, obtained server time and passed its cached Paper-prefix consistency check. The user confirmed broker-side Read-Only API remained checked. No broker login, permissions or session settings were changed. No orders, positions, account updates, executions or what-if requests were made.

**Result: limited acceptance, not a complete market-data pass.**

- Delayed type **3** was received for the stock and one option request; the other option's type remained unknown.
- **No independent bid/ask pairs** were observed. The automatic notebook path therefore stopped before selecting options from an unavailable stock reference price.
- A separate bounded diagnostic queried **two qualified December 9 SPY options** at a fixed teaching strike. This did not claim current ATM status or replace the notebook's missing reference price.
- **One of the two options** returned complete finite model IV/Delta/Gamma/Vega/Theta via delayed computation tick **83**. The other did not. These are model fields, not executable quotes, verified valuations or an account exposure calculation.
- Diagnostic window: **18:19:32–18:21:04 UTC**; the complete model callback was received at **18:20:40 UTC**. Receipt time does not establish exchange quote age or exact delay.
- All owned subscriptions were cancelled and the test clients disconnected; no cleanup errors were recorded. No other API clients or brokerage logins were disconnected.

The probe returned numeric codes 10090 and 10167. [IBKR's current error table](https://www.interactivebrokers.com/docs/tws-api/doc/error/codes) describes 10090 as missing subscription coverage for some requested tick types. Code 10167 was observed but was not found in that current table; it is not assigned a definitive explanation here. Neither code establishes that every Paper account is permanently unable to obtain real-time data.

## Recorder correction

RC4 wrapped callbacks after the library had cached some of them. This could hide price/data-type evidence from the recorder, so its first negative result must not be treated as proof of absent API data. RC5 rebuilds decoder bindings and rebinds the client's price fast-path before connecting. A regression test dispatches through the real decoder and cached client callback. A subsequent connected run received delayed-type evidence but still observed no independent price ticks in its bounded window.

Raw broker values, account identifiers, logs and screenshots are not distributed. This summary is about the particular tested session. It does not certify every TWS/Gateway build, full notebook flow, trading readiness or IBC startup. The two offline labs are unchanged.
