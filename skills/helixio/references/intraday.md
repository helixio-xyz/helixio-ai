# Intraday P&L and listed options

Use this for P&L between two times of day on perpetuals, spot holdings and
cash-settled options that expire at an instant. For a book of dated trades
between two closes, use `book.explain_pnl` in [risk](risk.md).

## Check the installed build

Helixio 0.2.0 on PyPI does not have these calls. They are on the `main` branch
of the `helixio` repository. Test for the function: a source build can also
report 0.2.0.

```python
import datetime as dt

from helixio import products, risk

available = hasattr(risk, "explain_intraday_pnl")
print("intraday P&L available:", available)
```

If it is missing, say so and offer a [source build](installation.md) in a
separate environment. Do not replace the calculation with your own formula or
with `equity_option`, which expires on a date.

## Ask for the inputs

| Input | Rule |
|---|---|
| Window | Two times with a time zone. The start is included and the end is not. |
| Contract | `products.LinearPerpetual`, `products.SpotPair` or `products.ListedOption` |
| Quantities | Signed, positive for long. Opening plus fills, transfers and settlement equals closing. |
| Marks | A `risk.MarkPrice` for each end with a position, no older than `max_mark_age` and not from after that end |
| Entry | `opening_average_entry`, needed to split realised from unrealised |
| Fills | Time, signed quantity and price. `fee` is an amount paid. `reference_price` gives the edge. |
| Cash | `risk.FundingPayment`, positive when received, and `risk.FeePayment`, positive when paid |
| Transfers | `risk.PositionTransfer` at the price the asset moved at |
| Option markets | A `risk.OptionMarket` at both ends or at neither: forward, decimal vol and discount factor |
| Settlement | One `risk.OptionSettlement` for the whole remaining size, at or after expiry |

Never invent a mark, a forward, a volatility or a funding payment. Helixio
fetches none of them and calculates no funding rate. Label synthetic inputs.

## Explain a perpetual

```python
if available:
    start = dt.datetime(2026, 12, 23, 9, tzinfo=dt.timezone.utc)
    end = start + dt.timedelta(hours=8)
    fresh = dt.timedelta(minutes=1)
    position = risk.PositionActivity(
        "BTC",
        products.LinearPerpetual("BTC", quote="USDC", settlement="USDC"),
        opening_quantity=2.0,
        closing_quantity=1.5,
        opening_mark=risk.MarkPrice(start, 100_000.0),
        closing_mark=risk.MarkPrice(end, 101_000.0),
        opening_average_entry=98_000.0,
        fills=[risk.PositionFill(start + dt.timedelta(hours=3), -0.5, 100_620.0, fee=20.0, reference_price=100_600.0)],
        funding=[risk.FundingPayment(start + dt.timedelta(hours=7), -15.0)],
    )
    report = risk.explain_intraday_pnl([position], start, end, max_mark_age=fresh)
    row = report.records().to_records()[0]
    sources = ("opening_move", "fills", "transfers", "funding", "fees", "residual")
    status = ("realised", "unrealised_change", "unrealised_transferred", "funding", "fees")
    assert abs(sum(row[name] for name in sources) - row["total"]) < 1e-6
    assert abs(sum(row[name] for name in status) - row["total"]) < 1e-6
    # 1.5 held for 1,000, 0.5 sold 620 up, less 20 of fees and 15 of funding.
    assert abs(report.total() - 1_775.0) < 1e-6
    print(f"{report.total():.2f} {report.settlement}")
```

`records()` has one row per position. The six `sources` say where the P&L came
from. The five `status` lines say whether it is realised. Both sum to `total`,
so never add the two groups together. `fill_records()` has one row per fill.

## Explain an option through expiry

```python
if available:
    expiry = dt.datetime(2026, 12, 25, 8, tzinfo=dt.timezone.utc)
    call = products.ListedOption(
        "BTC", quote="USDC", strike=100_000.0, expiry=expiry, kind=products.OptionKind.Call
    )
    opened = expiry - dt.timedelta(hours=8)
    later = expiry - dt.timedelta(hours=2)
    opening = risk.OptionMarket(opened, 100_500.0, 0.50)
    closing = risk.OptionMarket(later, 101_200.0, 0.55)
    held = risk.PositionActivity(
        "BTC call",
        call,
        opening_quantity=10.0,
        closing_quantity=10.0,
        opening_mark=risk.MarkPrice(opened, 920.0),
        closing_mark=risk.MarkPrice(later, 1_270.0),
        opening_average_entry=800.0,
        opening_market=opening,
        closing_market=closing,
    )
    report = risk.explain_intraday_pnl([held], opened, later, max_mark_age=fresh)
    why = report.option_records().to_records()[0]
    greeks = ("theta", "delta", "gamma", "vega", "volga", "cross", "discounting", "higher_order")
    assert abs(sum(why[name] for name in greeks) - why["model_move"]) < 1e-6
    assert abs(why["model_move"] + why["basis_move"] - why["opening_move"]) < 1e-6

    settled = risk.PositionActivity(
        "BTC call",
        call,
        opening_quantity=10.0,
        opening_mark=risk.MarkPrice(later, 1_270.0),
        opening_average_entry=800.0,
        settlement=risk.OptionSettlement(expiry, -10.0, 1_500.0),
    )
    after = risk.explain_intraday_pnl([settled], later, expiry + dt.timedelta(hours=1), max_mark_age=fresh)
    assert abs(after.total() - 10.0 * (1_500.0 - 1_270.0)) < 1e-6
    print(f"{report.total():.2f} before expiry, {after.total():.2f} through settlement")
```

The settlement quantity is the change in position, so a long settles with a
negative quantity. `settlement_cash` is already inside the other lines.

## Report the answer

- State the window in UTC, the settlement asset, the source of each mark and
  the total. Show fees as negative P&L.
- The split by Greek uses a European Black-76 model and the opening size. The
  total comes from the marks. `basis_move` is the change in mark less model.
- `higher_order` is what the Greeks leave. It can be large near expiry. Report
  it and do not spread it over the other lines.
- A line whose input was not given is `nan`. Name the missing input. Do not
  show it as zero.

## Refusals and limits

A `ValueError` names the problem. Common causes are a stale or missing mark,
a time without a zone, quantities that do not reconcile, and an option held
past expiry without a settlement. Get the missing record from the user.

A spot holding may be negative. Interest on a borrowed asset is not
calculated: give it as a `risk.FeePayment`.

Inverse and quanto contracts, early exercise and physical delivery are not
covered. Fills inside the window have an edge and a
later move but no split by Greek.

Complete programs, on `main`:
[perpetuals](https://github.com/helixio-xyz/helixio/blob/main/examples/python/workflows/explain_intraday_perpetual_pnl.py),
[spot](https://github.com/helixio-xyz/helixio/blob/main/examples/python/workflows/explain_intraday_spot_pnl.py) and
[options](https://github.com/helixio-xyz/helixio/blob/main/examples/python/workflows/explain_intraday_option_pnl.py).
