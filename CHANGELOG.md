# Public preview 0.1.0-rc5

Fixes callback recording discovered during the Lightbox Paper acceptance run: ib_async 2.2.0 caches its price fast-path and some decoder callbacks before the helper wraps them. Rebind the decoder/client callbacks before connecting, and test actual decoded messages and the cached price path. RC4 could fail to record prices/data type and stop option selection despite a successful connection. No order-related functionality was added. RC4 is superseded for connected queries; the offline labs are unchanged.

# Public preview 0.1.0-rc4

Adds opt-in read-only Paper TWS/IB Gateway connection, SPY quotes, a bounded option sample and raw model Greeks. Defaults remain offline; no account/position/order/execution/what-if requests. Tested serialization allowlist, startup privacy, callback evidence, timeout/cancellation cleanup and credential-free IBC template. Adds manual setup guides and optional IBC guidance with upstream retirement status. Offline/mocked validation is not a fresh broker-connected or IBC-startup certification. Existing payoff calculations are unchanged.

# Public preview 0.1.0-rc3

Initial public companion release, authorized by the author. Based on reviewed and corrected RC2: 33 passing tests and two offline notebooks. RC3 changes release metadata and reader links only; the calculations and order-object lessons are unchanged. Quant independently reviewed RC1; independent RC3 review is not claimed.

# Release candidate 0.1.0-rc2

Historical private review candidate. Addresses Quant RC1 findings: standalone Notebook startup, editable leg quantity/sign/price handling, consistent Python 3.12 constraints, CSV line endings, input validation, manifest/stray-file checks and isolated Notebook kernels. RC1 remains preserved as the reviewed snapshot. The stock-option BAG price remains an explicitly unverified non-economic placeholder. 

# Release candidate 0.1.0-rc1

Private review candidate; not yet published. Includes four synthetic option/stock payoff examples, unresolved ib_async order objects, and a synthetic portfolio Theta/beta-weighted Delta lesson. Reader links and package boundaries reviewed. Connected code, research datasets, manuscript, credentials and historical Git history are excluded. Validation does not establish trading suitability or broker support.
