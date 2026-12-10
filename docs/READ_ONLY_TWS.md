# Read-only Paper TWS / IB Gateway lab

[Notebook 02](../notebooks/connectivity/02_readonly_tws_quotes_greeks.ipynb) adds optional connection, SPY market data, chain definitions and model Greeks. The first two labs remain entirely offline. This notebook also defaults to a labeled synthetic schema example; running all cells does not connect. No credentials, accounts, broker captures or saved outputs are distributed.

## Setup and boundaries

Use Python 3.12 with `requirements-tested.txt`, including **ib_async 2.2.0**. Confirm **Paper** in the broker UI and keep **Read-Only API checked**. Do not change a live session or share/transfer a live login to run the example. This code cannot verify the broker-side checkbox. Paper-prefix checking is only an additional consistency test, never proof of identity or permissions.

TWS commonly uses Paper port 7497; IB Gateway commonly uses 4002. Read the actual UI port: these values are configurable. Select a spare, nonzero client ID. Client ID 0 is rejected to avoid binding manual orders. No client-ID probing, auto-reconnect, login automation, permission changes or server startup is included. The notebook accepts loopback only; remote users must prepare an appropriate local SSH tunnel separately. It does not operate a remote machine or a remote desktop.

Enable the connection only by changing all three explicit notebook flags after those UI checks. It requests SPY, option-chain definitions and at most four qualified SPY options. Missing stock price means no option selection. It chooses the earliest available expiry on or after the New York date and reports whether it is actually 0DTE. Strike selection uses a possibly delayed/stale reference and does not establish current ATM status. Requests and observation time have finite bounds; there is no repeated polling loop.

## Read-only implementation review

The reviewed helper calls `connectAsync(readonly=True, fetchFields=StartupFetch(0))`. In the installed **2.2.0** source, that flag combination still invokes the position-initialization method. A narrow subclass overrides that method to return an empty list without an API request. Order, execution and account-update startup fetches are disabled. Cached account identifiers received during the API handshake are used only for Paper-prefix consistency checking and never included in the report. Account holdings and balances are not requested.

The 2.2.0 client caches its price fast-path and some decoder callbacks during construction. The helper rebinds these before connecting so the recorder observes the same market-data-type and price events as the library ticker. A regression test dispatches through the real decoder and cached client path; direct wrapper-only tests would miss this defect.

The socket serializer accepts only the reviewed legacy-protocol message IDs for handshake, server time, contract details, option definitions, market-data type, market subscription and cancellation of this notebook's own data subscriptions. All other IDs—including order submission, cancellation, global cancellation, account and position requests—are rejected before serialization. Regulatory/paid snapshots and extra generic ticks are rejected. Streaming requests use existing market-data entitlements; this does not promise that brokerage market-data subscriptions are free.

This guard is defense in depth, not a Python security sandbox. Edited code and direct access to underlying transport objects can bypass application checks. The broker-side Read-Only setting remains required. `transmit=False` is not used as a safety barrier. This lesson has no order, modification, execution, exercise or what-if workflow. On completion, exception, timeout or task cancellation, the helper cancels its own quote streams and disconnects its own API client; it never cancels orders or disconnects TWS itself.

## Data quality and evidence

- Requested type and observed type are separate. Observed type comes from a callback: 1 live, 2 frozen, 3 delayed, 4 delayed-frozen. No callback means **unknown**, even if the library's ticker default is 1. Delayed requests may return live data when entitlements allow it.
- Bid/ask/last price callbacks and model-computation callbacks are recorded independently. Computation tick 83 is explicitly delayed. A model option price or model underlying price is never substituted for an independent bid/ask quote.
- Local callback receipt times and server time are recorded in UTC. They do not establish exchange quote timestamps or exact data age. Exact delay is left unknown. IBKR describes delays by feed/product; do not assume every returned field is exactly 15 minutes old.
- Missing, NaN, unset and invalid fields remain absent/null. Empty data is a valid observation. Options and underlying permissions may both be needed for Greeks; neither Paper status nor the TWS screen guarantees API availability.
- Greeks remain raw long-unit broker fields. No annual/day rescaling, position multiplication, portfolio aggregation or theoretical-model equivalence is asserted. Theta's exact convention is not independently established here. Finite fields do not establish executable prices, fills or accurate valuation.

## Validation status

The release validator executes the default notebook in a fresh process with networking and IB construction blocked. Tests also exercise opt-in validation, the real 2.2.0 startup path with a fake transport, every outbound message ID from 0 through 99, simulated quote/Greeks callbacks, mixed/missing fields, Paper consistency rejection, timeouts and cancellation cleanup. These are offline/mocked checks, not a fresh broker-connected acceptance test. The book's earlier delayed `ibapi` observations do not prove this `ib_async` notebook works with every TWS/Gateway build or account entitlement. Verify the notebook in your own Paper environment, retaining Read-Only API, before treating any output as broker evidence.

No raw broker outputs are committed. Clear notebook outputs before sharing; market-data licensing still applies. Report issues with synthetic inputs and numeric error codes, never account identifiers, raw broker error messages or screenshots. See [reporting guidance](../SECURITY.md).

## Sources checked December 9, 2026

- [IBKR: Options & Greeks](https://www.interactivebrokers.com/docs/tws-api/doc/md/option-greeks): model computations and underlying/option permissions.
- [IBKR: Delayed Market Data](https://www.interactivebrokers.com/docs/tws-api/doc/md/delayed-data): requested/observed types and delayed-data limitations.
- [ib_async source documentation](https://ib-api-reloaded.github.io/ib_async/_modules/ib_async/ib.html): background only; the web docs may describe newer versions. This release's implementation and tests target the locally inspected 2.2.0 source in the pinned environment.

[Book website](https://0dteoption.com/) · [Reader resources](https://0dteoption.com/resources/)


### Subsequent limited Paper check

See the [December 9 acceptance summary](READ_ONLY_ACCEPTANCE.md). The connection and some delayed model fields were observed, while independent quotes and the complete automatic notebook path remained unverified. RC5 fixes the cached callback recording issue found during that check. This does not constitute full broker/Gateway/IBC certification.
