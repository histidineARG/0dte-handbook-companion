# Common combos, expiry P/L and order mechanics — offline reader lab

Start with [00_common_combos_payoff_orders.ipynb](../notebooks/strategies/00_common_combos_payoff_orders.ipynb).
It explicitly imports **ib_async** and constructs `Option`, `Stock`, `Bag`, `ComboLeg`,
`LimitOrder`, `MarketOrder`, `StopOrder` and `StopLimitOrder` objects. It also builds bracket
and OCA teaching objects. It never constructs an IB session, connects or calls an order API.
Placeholder contracts are unresolved; every order has `transmit=False`. The notebook is
an executable Python lesson, **not an executable trading plan**.

## Run without a broker

Use Python 3.12 for this reviewed release and its tested dependency set and install the package's dev/notebook dependencies:

```bash
python -m pip install -r requirements-tested.txt
python -B tools/validate_offline_release.py --tests
jupyter lab notebooks/strategies/00_common_combos_payoff_orders.ipynb
```

The separate-working-copy regeneration commands in the reader guide write four CSV payoff curves and `examples.json`; the plot script writes PNG/SVG.
The notebook displays the four curves, risk summaries and API objects. Output is synthetic;
there are no market quotes, Greeks, what-if margin results or broker fills in this new lab.
The payoff module reuses `payoff.pnl_at` and computes global piecewise-linear expiry bounds
on S≥0, rather than labeling a truncated graph as maximum loss. Total costs may be passed to
`Example`; the displayed examples use zero costs and exclude dividends, interest and assignment paths.

## Four structures and known-answer examples

All inputs below are invented, share one underlying/expiry per strategy and use multiplier
100 for options and one for stock. Symbols/expiries in the notebook are placeholders.

| Structure | Signed position and entry | Expiry P/L per one-share-equivalent, before costs | Max gain / max loss in dollars | Break-even |
|---|---|---|---|---|
| Covered call | +100 shares at 100, −1 call K=105 at 2 | `min(S,105) - 100 + 2`, ×100 | 700 / 9,800 | 98 |
| Short put | −1 put K=95 at 2 | `2 - max(95-S,0)`, ×100 | 200 / 9,300 | 93 |
| Iron condor | +90P at .5, −95P at 1.5, −105C at 1.5, +110C at .5 | `2 - min(max(95-S,0),5) - min(max(S-105,0),5)`, ×100 | 200 / 300 | 93 and 107 |
| Iron butterfly | +90P at 1, −100P at 4, −100C at 4, +110C at 1 | `6 - min(abs(S-100),10)`, ×100 | 600 / 400 | 94 and 106 |

Stock becoming worthless drives the covered-call loss: collecting call premium does not
remove share risk. A cash-secured label requires funding review (95×100 gross strike cash in
this short-put example before considering permitted credit treatment), not simply knowing
that expiry maximum loss is 9,300. Equal-width spread bounds assume complete matching legs;
execution, fees, early assignment and stock delivery may produce different realized paths.

These are **expiry** payoffs, not today's mark-to-market value or Greeks. To assess an open
position, use current qualified contracts, valid timestamps, remaining time and suitable
volatility inputs. A flat volatility or unchanged spot does not guarantee an actual close price.

![Four synthetic expiry P/L curves](assets/common-combo-payoffs.png)

[Committed sample CSV/JSON](../examples/strategy_lab_output/) contains invented inputs and payoff output only.

## How the order representations map to the strategy

- **Already own shares:** construct the matching short-call order only, after verifying
  coverage. Buying that call back closes the option, not the shares. A buy/write is a different
  stock-plus-option BAG (100 shares bought per standard call sold); the notebook shows both.
- **Short put:** single `Option` with SELL entry and BUY-to-close exit. No BAG is required.
- **Iron condor / butterfly:** construct four `ComboLeg`s with explicit ratios/actions in one
  `Bag`. For the exact long-wing/short-body orientation shown, BUY BAG at a negative limit
  represents entry credit; SELL of the identical BAG at a negative price pays closing debit.
  Reversing BAG orientation changes the interpretation. Do not copy a sign without its legs.
- **Contract IDs:** zero IDs in the lab are deliberately unresolved, not synthetic qualified
  broker contracts. Actual placement needs verified IDs, expiry, class, multiplier, venue,
  account permissions and price increments. No working brokerage contract is generated here.

## Take-profit, stop, bracket and OCA

For a one-leg short entered at 2, a BUY limit at 1 would retain 1 before costs; a BUY stop
trigger at 3 illustrates a loss of 1 if executed there. For the condor's exact signed BAG,
entry BUY at −2 and closing SELL at −1 retain 1; a closing debit of 3 corresponds to SELL at −3.
These 50% examples are invented, not recommended parameters. Trigger level is not a fill price.

A bracket links an entry and children through `parentId`. OCA links alternative exits and has
quantity/cancellation behavior to check after partial fills. The notebook uses placeholder
IDs and all transmit flags false. Its bracket illustration is **separate** from its post-fill
OCA illustration: sending both would risk duplicate exits. The lab never activates the final
child or sends an order to TWS. Product/venue acceptance of combo stop orders and negative
prices must be independently verified; the arithmetic preview does not establish support.

Market orders have no execution-price cap; limits may not fill. Stop-limits can trigger and
remain unfilled. Day/GTC examples describe duration, not universal eligibility or hours.
A broker may simulate a stop and reject some combinations of product, routing and order type.

## Modify and cancel

A draft changed in memory is not an accepted revision. For a working order, preserve and check
its broker identity, account, client and intended remaining quantity. Inspect acknowledgment,
executions and the read-back before treating it as modified. A filled order is a different state.
The notebook makes a local copy and changes a draft price only; it sends no revision request.

On timeout, request cancellation only for the intended owned order and wait for broker status.
A racing fill or partial fill may still occur; inspect filled/remaining quantity, executions,
positions and working sibling exits before retrying. Do not use global cancellation as a
convenience cleanup. The archived chapter-15 attempt showed 201/202 rejection/cancellation;
a successful modify and its paper capture remain pending.

## Validation scope

This download contains only offline calculations and unresolved order objects. It does not include the older connected notebooks, account helpers, CLI, IBC, research datasets or manuscript. No broker connection, market-data retrieval, margin preview, order acknowledgment, modification, cancellation or fill is certified by running it. A local draft is not a broker request. Use the book's separate validation checklist before any supervised paper experiment; no live-activation instructions are provided here.

## Sources and status

Checked December 8, 2026: OIC [covered call](https://www.optionseducation.org/strategies/all-strategies/covered-call-buy-write)
and [short iron butterfly](https://www.optionseducation.org/strategies/all-strategies/short-iron-butterfly)
for structure/risk context; calculations above independently tested from signed-leg formulas.
IBKR's legacy [spread contracts](https://interactivebrokers.github.io/tws-api/spread_contracts.html),
[basic orders](https://interactivebrokers.github.io/tws-api/basic_orders.html),
[brackets](https://interactivebrokers.github.io/tws-api/bracket_order.html) and
[OCA](https://interactivebrokers.github.io/tws-api/oca.html) describe API structure. Those pages
identify themselves as deprecated; verify current IBKR documentation and the installed versions
before any connected demonstration. Offline construction with the installed `ib_async` is the
only API capability validated here, not broker support, acceptance, what-if or fills.


`transmit=False` does not prevent an API request: passing an order to `placeOrder` can still create a held order in TWS. These objects must never be sent. The buy/write numeric limit is a non-economic placeholder; stock-option BAG price units are not verified by this lesson.
