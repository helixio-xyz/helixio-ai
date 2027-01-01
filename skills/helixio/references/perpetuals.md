# Funding and cash of a perpetual

Use this to work out a funding rate, accrue the funding of a perpetual,
or replay a position's events into its cash. To explain P&L between two times,
use [intraday P&L](intraday.md).

## Check the installed build

These calls need Helixio 0.2.3 or later. Test for the class before using it.

```python
import datetime as dt

from helixio import products, risk

available = hasattr(risk, "PerpetualLedger")
print("perpetual ledger available:", available)
```

If it is missing, say so and offer to [upgrade](installation.md). Do not
replace the calculation with your own formula.

## Choose the call

| Question | Call |
|---|---|
| What hourly rate does a premium give? | `risk.funding_premium`, then `risk.FundingPolicy(...).hourly_rate` |
| What accrued while the size and rate changed? | `risk.accrue_funding` |
| What is paid on the size held at each payment time? | `risk.periodic_funding` |
| What are the cash, size and entry price after these events? | `risk.PerpetualLedger(...).replay` |

`accrue_funding` and `periodic_funding` are different rules and give different
payments. Ask which one the contract uses.

## Ask for the inputs

| Input | Rule |
|---|---|
| Rules | Convergence hours, interest rate and bound, minimum and maximum rate. All rates are decimals per hour. |
| Rates | A `risk.FundingRate(time, hourly_rate, price)` for each change, and `max_rate_age` |
| Index | `risk.FundingIndex` levels in place of rates, never both |
| Position | Signed quantities, positive for long, with every fill and transfer |
| Events | An `id` for each, unique within the position, and a time with a time zone |
| Settlement | The settlement price of each event that settles the position first |

A rate is positive when a long position pays. A payment is positive when
received. Divide a rate quoted for eight hours by eight.

Never invent a rate, a rule, a settlement price or an event. Helixio fetches
none of them and holds no exchange's rules. Label synthetic inputs.

## Work out and accrue funding

```python
if available:
    start = dt.datetime(2026, 12, 23, 9, tzinfo=dt.timezone.utc)
    hour = dt.timedelta(hours=1)
    contract = products.LinearPerpetual("Share index", quote="USD", settlement="USD")
    policy = risk.FundingPolicy(
        convergence_hours=8.0,
        interest_rate=0.0001 / 8.0,
        interest_bound=0.0005 / 8.0,
        min_rate=-0.001,
        max_rate=0.001,
    )
    premium = risk.funding_premium(5_010.0, 5_012.0, 5_000.0)
    hourly = policy.hourly_rate(premium)
    position = risk.PositionActivity(
        "Share index",
        contract,
        opening_quantity=10.0,
        closing_quantity=6.0,
        fills=[risk.PositionFill(start + hour, -4.0, 5_000.0)],
    )
    accrual = risk.accrue_funding(
        position,
        start,
        start + 2 * hour,
        rates=[risk.FundingRate(start, hourly, 5_000.0)],
        max_rate_age=2 * hour,
        settlements=[start + hour],
    )
    # Long 10 for an hour, then 6 for an hour that is not paid yet.
    assert abs(accrual.paid() + 10 * 5_000.0 * hourly) < 1e-9
    assert abs(accrual.closing_accrued + 6 * 5_000.0 * hourly) < 1e-9
    print(f"{hourly:.7f} paid {accrual.paid():.3f} accrued {accrual.closing_accrued:.3f}")
```

`accrual.payments` goes into the `funding` of a `PositionActivity`. Pass
`closing_accrued` as the next window's `opening_accrued`.

## Replay a position

```python
if available:
    events = [
        risk.LedgerEvent.trade("t1", start, 10.0, 5_000.0, fee=5.0),
        risk.LedgerEvent.settlement("s1", start + 8 * hour, 5_040.0),
        risk.LedgerEvent.close("t2", start + 12 * hour, 5_060.0, fee=6.0, settlement_price=5_050.0),
    ]
    opened = risk.PerpetualLedger(contract, start, cash=10_000.0)
    ledger = opened.replay(
        events,
        start + 24 * hour,
        rates=[risk.FundingRate(start, 0.00001, 5_000.0)],
        max_rate_age=24 * hour,
    )
    # 10 made 60 each, less 12 hours of funding at 0.50 and 11 of fees.
    assert abs(ledger.trading_settled - 600.0) < 1e-9
    assert abs(ledger.cash - (10_000.0 + 600.0 - 6.0 - 11.0)) < 1e-9
    again = ledger.replay(events, start + 25 * hour)
    assert abs(again.cash - ledger.cash) < 1e-9
    print(f"cash {ledger.cash:.2f} after {len(ledger.records())} events")
```

- `replay` returns a new ledger and leaves the first unchanged.
- An event with a `settlement_price` first pays the funding and the P&L of the
  whole size held up to that price. Without one, only the closed size's P&L is
  paid and funding stays in `pending_funding`.
- An event already applied is ignored. A different event with its `id` is
  refused, and so is a new event before the ledger's time.
- `average_entry` is the traded price. `settlement_price` is what P&L was last
  paid up to. Use `unrealised(mark)` for the first and `unsettled(mark)` for the
  second. Do not add them together.
- `equity(mark)` is cash, pending funding and unsettled P&L together.

## Report the answer

- State the times in UTC, the settlement asset, and the source of the rates,
  prices and events.
- Show trading, funding, fees and cash moved apart. They sum to the change in
  cash.
- Say that the result comes from the events supplied. A missing event is not
  detected.

## Refusals and limits

A `ValueError` names the problem. Common causes are a time without a zone, a
missing or old rate, a changed event with a known `id`, and a quantity that does
not reconcile. Get the missing record from the user.

A ledger holds one position. Since Helixio 0.3.0 the contract can also be a
`products.InversePerpetual`, paid in its underlying, or a
`products.QuantoPerpetual`, paid in a third asset at a fixed rate. Report their
amounts in the settlement asset. See `workflows/settle_perpetuals_in_other_assets`.

Margin needs the whole account and the venue's rules, which the user supplies.
Use `risk.standard_margin` or `risk.portfolio_margin`, not this ledger. Results
have not been compared with an exchange's settlement records.

Complete programs: `workflows/accrue_perpetual_funding` and
`workflows/replay_perpetual_ledger`.
