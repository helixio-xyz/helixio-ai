# Risk, scenarios and P&L

## Measures

For a general risk request, choose the measures for each instrument. For
bonds and interest rate swaps report signed DV01 and bucketed DV01. For a
single-name or index CDS report signed CS01. For other products check the
product card and the installed catalogue before choosing sensitivities.
An explicit request such as "DV01 only on the CDS" overrides these defaults.

For a mixed book, group positions by applicable measure and currency. Use
`report_by_trade` to preserve trade IDs and the original order. Reconcile
each set of buckets to the total on the same basis. Keep zero-rate buckets
separate from par-quote ladders. Identify missing inputs for any unavailable
measure. Never report a missing value as zero.

A measure is a preset (`hlx.risk.rates.PAR_LADDER`), a `hlx.risk.Measure`, or a
spelling: `"npv"` or `"delta:<axis>[:<basis>[:<aggregation>]][:<scale>]"`.
`hlx.risk.catalogue()` lists every preset with its spelling, default scale, how
it is computed and what it requires.

| Class | Presets |
|---|---|
| (none) | `hlx.risk.NPV` |
| `hlx.risk.rates` | `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `REPO01`, `VEGA`, `VEGA_LADDER`, `VEGA_PAR`, `VEGA_PAR_LADDER`, `MARKET_VEGA`, `FUTURE_DELTA` |
| `hlx.risk.credit` | `CS01`, `CS01_BUCKETED`, `CS01_BY_CURVE`, `PAR_CS01_LADDER`, `SPREAD01`, `RECOVERY01`, `RECOVERY_BUMPED`, `RECOVERY_QUOTE_HELD`, `CORRELATION`, `CORRELATION_BUMPED`, `CREDIT_VEGA`, `CREDIT_VEGA_LADDER` |
| `hlx.risk.fx` | `FX_DELTA`, `FX_VEGA`, `FX_VEGA_LADDER` |
| `hlx.risk.inflation` | `INF01`, `INF01_BUCKETED`, `INF01_LADDER`, `INFLATION_VEGA`, `INFLATION_VEGA_LADDER` |
| `hlx.risk.equity` | `EQUITY_DELTA`, `EQUITY_VEGA` |

What the names mean:

- `DV01` is the P&L for every zero rate moving up 1bp. `PAR_DV01` is the P&L
  for every par quote moving up 1bp and the curve being rebuilt.
- A `_BUCKETED` measure sums onto the tenors the curves at risk were quoted
  at (`1Y`, `3Y`, `5Y`), one row per quoted tenor, zero where there is no
  risk. Curves quoted at no tenor fall back to `1y`, `2y`, `5y`, `10y`, `30y`.
- A `_LADDER` splits the measure by pillar or quote, one row each. A par ladder
  sums to its par total and is labelled by the quoted tenor.
- Par measures require a curve calibrated from quotes (a ladder).
- Vega measures require the vol surface on the market.
- The catalogue's `how` column says which call answers a preset. Most are
  `report`; `MARKET_VEGA` is `book.market_vega(...)` and the `_BUMPED` credit
  measures are `book.credit_bumps(...)`.

## Reporting

```python
import datetime as dt
import helixio as hlx

valuation = dt.date(2026, 11, 2)
sheet = {"USD-SOFR-OIS": {"1Y": 0.0372, "2Y": 0.0362, "3Y": 0.0361,
                          "5Y": 0.0368, "10Y": 0.0389, "30Y": 0.0405}}
market = hlx.MarketContext(valuation).with_recipe_quotes("USD", sheet)
sofr = hlx.templates.get("USD-SOFR-OIS")
book = hlx.Book(
    [("RCV-5Y", sofr.swap(valuation).with_maturity("5Y").with_notional(25e6).with_fixed_rate(0.0375).build(), 1.0),
     ("PAY-2Y", sofr.swap(valuation).with_maturity("2Y").with_notional(40e6).with_fixed_rate(0.0370).with_side(hlx.products.Side.Payer).build(), 1.0)],
    market=market,
)

answerable = book.available_measures().to_dict()["name"]
report = book.report([hlx.risk.NPV, hlx.risk.rates.DV01, hlx.risk.rates.PAR_DV01, hlx.risk.rates.PAR_LADDER])

par_dv01 = report.where(measure="PAR_DV01").one("value")
ladder = report.where(measure="PAR_LADDER").to_map("label", "value")
assert abs(sum(ladder.values()) - par_dv01) < 1e-6      # the ladder sums to its total

by_trade = book.report_by_trade([hlx.risk.rates.PAR_DV01])
values = book.npv_by_trade()                            # trade, currency, local and reporting value
```

- Rows are `(measure, label, value, scale, curve, date)`. `label` is the
  measure's name for a single number (`dv01`) and the tenor, bucket or curve
  for a row of a ladder.
- A preset reports in its default scale (`bp` for DV01). A bare spelling such
  as `"delta:rate"` reports per unit, ten thousand times larger. Read `scale`.
- `book.reporting_in("USD")` returns a book that converts every trade to one
  currency. It needs FX spots on the market.
- A single instrument reads without a book: `instrument.npv(market)`,
  `instrument.par_rate(market)`, `instrument.cashflow_records(market)`. The
  cashflow rows' `pv` column sums to the value.

## Several books: a portfolio

A book describes itself with six optional text fields: `name`, `portfolio`,
`desk`, `business`, `trading_location` and `accounting_treatment`. A
`hlx.Portfolio` holds books on one shared market and reporting currency and
reads them by those fields.

```python
ny = hlx.Book(
    [("NY-5Y", sofr.swap(valuation).with_maturity("5Y").with_notional(25e6).with_fixed_rate(0.0375).build(), 1.0)],
    name="NY-SWAPS", desk="RATES", trading_location="NYC",
)
ldn = hlx.Book(
    [("LDN-2Y", sofr.swap(valuation).with_maturity("2Y").with_notional(40e6).with_fixed_rate(0.0370).with_side(hlx.products.Side.Payer).build(), 1.0)],
    name="LDN-SWAPS", desk="RATES", trading_location="LDN",
)
portfolio = hlx.Portfolio([ny, ldn], market=market, reporting_currency="USD")

by_location = portfolio.report([hlx.risk.rates.DV01], by="trading_location")   # leading `trading_location` column
whole = portfolio.report([hlx.risk.rates.DV01]).one("value")                    # the consolidated figure
assert abs(sum(by_location["value"]) - whole) < 1e-6    # first-order measures sum across groups

london = portfolio.matching(trading_location="LDN")      # a portfolio of the books that match
groups = portfolio.by("desk", "trading_location")        # [(key, Book)]: every book verb applies to a group
consolidated = portfolio.consolidated()                  # one book of every trade, risk netted across books
assert ldn.labelled(desk="MACRO").label("desk") == "MACRO" and ldn.label("desk") == "RATES"
```

- The portfolio owns the market and the reporting currency. A market a member
  book carries is not read.
- `report(measures, by=...)` and `explain_pnl(d1, d2, by=...)` take one field
  name or a list. Without `by` they are the consolidated book's.
- `portfolio.explain_pnl(d1, d2, by="desk")` returns `total()`, the portfolio's
  `ExplainReport`, and `records()`, the groups' legs under a `desk` column. It
  fetches each date once for all the books, so the groups' legs sum to the
  portfolio's. Like `book.explain_pnl`, it needs a market with a data source.
- Use `by` when you need a group as a book (carry and roll, a scenario, a
  ladder by trade). Use the grouped `report` and `explain_pnl` for one table
  across all the groups.
- A field outside the six raises `ValueError`. An unset field groups under
  empty text, and `matching(desk="")` selects the books where it is unset.
- No field changes a number. `accounting_treatment` is a label to slice by.
- See `examples/python/workflows/slice_a_portfolio_by_desk.py`.

## Carry and roll

`book.carry_roll(horizon)` reads the book's P&L to a horizon on today's market
alone: a date, or a tenor (`"3M"`) from the market's date. Four legs, each in
money and in bp of the book's DV01:

| leg | what it is |
|---|---|
| `cash` | what the book is paid after today and up to the horizon |
| `carry` | swaps: the value with forwards realised (today's curves read forward to the horizon) less today's. Bullet bonds: the value at the horizon at today's yield less today's, net of funding |
| `roll` | the value on a static curve (today's quotes rebuilt at the horizon) less the carry scenario's value |
| `total` | the three summed |

```python
cr = book.carry_roll("3M")
cr.records()                                   # leg, value, bp
cr.amount("roll"), cr.bp(hlx.risk.CarryRollLeg.Roll)            # money and bp of DV01
cr.held(), cr.assumed()                     # inputs held at today's values; assumptions
per_trade = book.carry_roll_by_trade("3M")  # trade, leg, value, bp: each trade's own bp
```

- The market needs quotes to rebuild: fetched from a source, or built with
  `with_recipe_quotes`. A market of hand-pinned curves raises `ValueError`.
- A bond is funded at the market's repo curve for its currency; where none is
  held, at the discount curve plus `repo_spread` (default `0.0015`, 15bp),
  which `assumed()` names. Pass `repo_spread=` for another spread.
- Vols, credit and inflation curves, marks, FX spots and bond spreads are held
  at today's values and listed in `held()`.
- A DV01-matched package nets to no DV01, so its book-level `bp` is empty
  (`None`, NaN in the table). Read `carry_roll_by_trade` for each leg's bp.
- See `examples/python/rates/swap_carry_roll.py`.

## Scenarios

A scenario is a named list of shifts. `book.under(scenario)` returns a new book
on the shocked market:

```python
parallel = hlx.Scenario("+25bp").shift("rate_quotes(discount(USD))", 0.0025)
pnl = book.under(parallel).npv() - book.npv()
first_order = report.where(measure="DV01").one("value") * 25
```

A selector names what moves, in the spelling `market.contents()` uses:

| Selector | Moves |
|---|---|
| `"rate"`, `"credit"` | every input on that axis |
| `"discount(USD)"`, `"projection(USD-SOFR)"` | one curve's zero rates |
| `"rate_quotes(discount(USD))"` | the par quotes the curve was solved from; the curve is rebuilt |
| `"credit(NORTHWIND/SeniorUnSec/XR14/USD)"` | one hazard curve |
| `"fx(EUR/USD)"` | an FX spot (relative by default) |
| `"fx_vol(EUR/USD)"`, `"fx_rr(EUR/USD)"`, `"fx_bf(EUR/USD)"` | an FX smile's level and shape |

`shift_type="absolute"` or `"relative"` asks for the other kind of move where
an input has both. `hlx.Selector` builds the same values from typed parts and
refuses a misspelt one where it is written. Shifts apply in order, so chained
`.shift(...)` calls compose.

## P&L between two markets

```python
moved = {t: {k: v + 0.0001 for k, v in q.items()} for t, q in sheet.items()}
after = hlx.MarketContext(valuation).with_recipe_quotes("USD", moved)

explain = hlx.risk.explain_pnl(book, market, after)
by_axis = explain.records().to_map("axis", "value")     # resets, rate, credit, fx, ...
rate_pnl = by_axis["rate"]                           # what the quote move made
```

- `hlx.risk.explain_pnl` attributes the move from one market to another, axis by
  axis. `book.explain_pnl(date1, date2)` does the same between two dates of
  the market the book carries.
- `hlx.risk.reset_pnl` reads what each newly published fixing made.
- `hlx.risk.predicted_pnl` is the first-order prediction from the risk.
- `hlx.risk.reconcile` compares two risk reports.
- For perpetuals, spot and options between two times of day, see
  [intraday P&L](intraday.md). For a perpetual's funding and cash, see
  [perpetuals](perpetuals.md).

See `examples/python/workflows/sofr_desk_day.py` and
`examples/python/workflows/mark_a_daily_close.py`.

## Repeated risk and independent shocks

Use the two swaps from Reporting and the one basis point quote move above.
Both swaps depend on the changed USD curve. The cache reports two repriced
positions for the shock and zero when returning to the original market.
The order of the results follows the input, even with multiple workers.

```python
from math import isclose

cache = hlx.BookCache(book, market, workers=2)
batch = cache.prices([market, after, market])
assert [count for pv, count in batch] == [0, 2, 0]
assert batch[0] == batch[2]
frame, count = cache.risk_on(after)
assert (frame.npv(), count) == cache.npv_on(after)

pool = hlx.RiskPool(book, workers=2, tape_bytes=4_194_304)
full = pool.risk_on(after)
assert isclose(full.npv(), batch[1][0], abs_tol=1e-8)
for cached, direct in zip(frame.read("rate")["value"], full.read("rate")["value"], strict=True):
    assert isclose(cached, direct, rel_tol=1e-10, abs_tol=1e-8)
```

Use `BookCache` when many trades can reuse the base result. Each shock
is compared with the same base. A date change, new market key or fixing
change can require a full pass. The count measures repriced positions,
not risk factors. For full revaluations, `RiskPool` reuses worker tapes.
The byte target is per worker. Supply complete markets and recreate
both objects after changing trades. Rebuild the cache for a new base.

For future exposure, first align the scenario dates and net the signed
trade values within each path. Follow the [collateral walkthrough](exposure.md)
to compute exposure and compare conditional and independent CVA.

## Bond analytics

Yield-space numbers are methods of the bond, not risk measures, and need no
market:

```python
bond = hlx.products.fixed_rate_bond(
    "USD", dt.date(2026, 8, 15), dt.date(2036, 8, 15),
    coupon=0.04125, frequency=hlx.dates.Frequency.SemiAnnual, day_count=hlx.dates.DayCountFraction.ActActIcma,
)
settlement = dt.date(2026, 11, 3)
accrued = bond.accrued(settlement)
yld = bond.yield_(101.25, settlement, hlx.bonds.PriceBasis.Clean, hlx.bonds.YieldConvention.UsStreet)
duration = bond.modified_duration(yld, settlement, "ust")
dv01 = bond.dv01(yld, settlement, "ust")
```

Curve-space numbers take a market: `hlx.bonds.z_spread(bond, market, price,
"clean")`, `hlx.bonds.callable_oas(...)`, `hlx.bonds.yield_to_worst(...)`. To
book a bond, pass `bond.instrument()`.

## Reconcile a report before presenting it

For the synthetic rates book above, compare the requested measures with the
available set. Keep unavailable results separate from measured zeros.

```python
missing = {"DV01", "EQUITY_DELTA"} - set(answerable)
assert "DV01" not in missing
assert "EQUITY_DELTA" in missing
print("Unavailable on this book", sorted(missing))
```

1. Reconcile local and reporting currency values by trade before aggregating
   by desk. State the reporting currency, signed quantity and shock scale.
2. For a scenario, describe which quote or curve moved and what was held
   fixed. Reprice a derived book and keep the base market for comparison.
3. For carry and roll give the horizon and fixing assumptions. Use trade
   breakdowns when the aggregate bp denominator vanishes.
4. For P&L explain_pnl, reconcile the total with the change between dated marks.
   Show residuals, changed positions and missing observations separately.
5. For FpML positions retain the party perspective and the refusal table.
   Disclose excluded trades before reporting portfolio totals. Replay
   `workflows/book_trades_from_fpml` for party reversal and a malformed input,
   then `workflows/slice_a_portfolio_by_desk` for grouped reporting.
