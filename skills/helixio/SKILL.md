---
name: helixio
description: Install Helixio, navigate Python documentation, diagnose setup, discover recipes, price and risk fixed-income trades with the helixio Python library (`import helixio as hlx`), from desk requests such as "price 10k usd sofr 5y5y, roll and carry 3m", "5y vs 10y zaronia" or "10k SAGB 10Y vs 10y swap". Covers building a market from quotes, booking swaps, bonds, FX, credit, inflation, equity and options, sizing by DV01, and reporting NPV, DV01, ladders, carry and roll, scenarios, P&L explain, intraday P&L on perpetuals, spot and listed options, perpetual funding and cash, exposure, collateral and wrong-way risk. Use when code imports helixio, or when the user asks to price, value, size, hedge, carry or risk a rates, FX, credit or bond trade and helixio is installed or available to install.
---

# helixio

helixio is a fixed-income pricing and risk library: a Rust core (`helixrs`)
with Python bindings. Python marshals and the core calculates, so every number
comes from the library. Do not re-derive one by hand unless the user asks for a
check, and never invent a methodology the library does not have.

Check [compatibility.toml](compatibility.toml) against the active Python
interpreter and package versions before using examples. If versions differ,
inspect installed help and the required symbols. For a missing API, report
the mismatch and use a compatible checkout before running that example.

For a user-defined Python formula, see the [QAD example](references/installation.md#python-formula-derivatives).
Report the order and units of the inputs with the gradient.

## Setup and documentation

Read [installation and troubleshooting](references/installation.md) for setup, a version mismatch or a missing dependency. For an API question start with installed help.


```python
import helixio as hlx
print(hlx.__version__)
```

If the import fails, install the pinned release from PyPI. It needs Python
3.12+. Helixio 0.3.0 ships wheels for Linux, macOS and Windows, each for x86-64 and ARM64.

```sh
python -m pip install helixio==0.3.0
```

If neither works, say so. Do not substitute another library and present its
numbers as helixio's. Backward compatibility is not guaranteed, even for patch
releases. Check `help(...)` on the installed package when versions differ.

## Read the request first

A desk request is jargon. Read every word against
[references/desk_glossary.md](references/desk_glossary.md) before writing code.
The words that change the trade:

- **Size.** Ask whether an ambiguous "10k" means notional, face or DV01
  per bp. Confirm the currency and whether a target applies per leg or in total.
  50mm means 50 million. 50 yards means 50 billion.
- **Direction.** Confirm payer or receiver before computing a signed value
  when the side is unclear. A par quote alone needs no position direction.
  The worked examples assume the stated terms have been confirmed.
- **Tenor.** "5y5y" is a 5Y swap starting 5Y forward; "5y vs 10y" and "5s10s"
  are a curve spread, 10Y less 5Y.
- **Quote sources.** For live prices or a historical close, use a
  [configured data source](references/markets.md#a-data-source) or quotes
  supplied by the user. If a real close is missing, report the gap and ask
  before switching sources. Label every synthetic input and result as
  illustrative.

## Price and risk requests

For valuation alone, return the available price or NPV. A missing DV01,
bond price breakdown or risk ladder does not invalidate a valuation.
When a bond calculation needs a clean price input and none was supplied,
use **100.0 per 100 face** and disclose the par assumption. Preserve supplied
quotes and their basis. Never replace a requested market observation, a
computed price or a missing model result with par.

For risk, infer measures from each position and the user's intent, including
follow-ups about the last trade. Explicit measures take priority. Use the
same positions, valuation date and market. See [risk measures](references/risk.md).
Helixio computes the sensitivities. Keep DV01 and CS01 totals separate.

## Desk request to calls

| The desk says | The call |
|---|---|
| price X at mid, "where is X" | `template.swap(date).with_maturity("5Y5Y").at_par(market)`, then `.par_rate(market)` |
| confirmed 10k DV01 of X | `book.add(id, instrument, dv01=10_000)` |
| bond or interest rate swap risk | `book.report([hlx.risk.rates.DV01, hlx.risk.rates.DV01_BUCKETED])` |
| CDS or CDS index risk | `book.report([hlx.risk.credit.CS01])` |
| carry and roll for N months | `book.carry_roll("3M")`, `book.carry_roll_by_trade("3M")` |
| "5y vs 10y", 5s10s, fly | two or three `par_rate` reads, differenced in bp |
| what if rates +25 | `book.under(hlx.Scenario("+25bp").shift(...))` |
| repeated risk or independent shocks | `hlx.RiskPool(book)` or `hlx.BookCache(book, base)` |
| EE, ENE, PFE or valuation adjustments | `hlx.ExposureProfile(times, paths)` for one netting set |
| margin, eligible assets or switching fees | `hlx.MarginAgreement`, `hlx.CollateralPath`, `hlx.CollateralAsset`, `hlx.CollateralBasket` |
| P&L since yesterday | `book.explain_pnl(d1, d2)`, or `hlx.risk.explain_pnl(book, before, after)` |
| P&L between two times of day, perpetuals, spot, options expiring at an hour | `hlx.risk.explain_intraday_pnl`: see [intraday P&L](references/intraday.md) |
| a perpetual's funding rate, accrued funding, or cash after trades and settlements | `hlx.risk.accrue_funding`, `hlx.risk.PerpetualLedger`: see [perpetuals](references/perpetuals.md) |
| initial and maintenance margin of an account of perpetuals, options and collateral | `hlx.risk.standard_margin` or `hlx.risk.portfolio_margin`, under rules the user states: example `workflows/explain_account_margin` |
| where an account is breached, or what closing part of it does | `hlx.risk.liquidation_boundary`, `hlx.risk.partial_closeout`: example `workflows/map_liquidation_and_close_part` |
| straddles, condors and other packages of listed options | `hlx.products.OptionPackage`: example `workflows/hedge_option_package` |
| a volatility surface from an option chain | `hlx.vols.calibrate_listed_vols`: example `workflows/fit_listed_vols` |
| risk-neutral probability of when a Bermudan or callable swap is exercised | `instrument.exercise_probabilities(market)` |
| CVA and DVA of one uncollateralised swap | `hlx.risk.swap_credit_adjustments`: example `collateral/swap_credit_adjustments` |
| risk or P&L by desk, book, location | `hlx.Portfolio(books, market=market).report(measures, by="desk")`, `.explain_pnl(d1, d2, by="desk")` |
| a bond's yield, spread, DV01 | `bond.yield_(...)`, `hlx.bonds.z_spread(...)`, `market.bond(id)` |
| the 10Y SAGB, the current 10Y | `market.bond("ZAR-GOVT-10Y")` with a source that supplies benchmark bonds |

See [worked examples](references/worked_examples.md) for SOFR carry and roll,
the ZARONIA 5s10s spread and a SAGB versus swap portfolio.

## Ask the library instead of guessing

A name that is not in this file is not a reason to invent one:

| Question | Call |
|---|---|
| Which templates (conventions) exist? | `hlx.templates.catalogue()` |
| What does a template set? | `hlx.templates.get(code).conventions()` |
| Which curves can a bare market build, from which quotes? | `hlx.MarketContext(date).recipes()` |
| What does this market hold? | `market.contents()`, `market.has(kind, key)` |
| What does this trade need from a market? | `instrument.market_data_needs()`, `instrument.fixings_needed(date)` |
| Which measures exist, and what does each require? | `hlx.risk.catalogue()` |
| Which measures can this book answer? | `book.available_measures()` |
| Which values does a convention take? | `hlx.dates.DayCountFraction.members()`, and so on for any vocabulary class |
| What does this function take? | `help(hlx.products.fx_option)`; every export has a docstring |

## Rules of the surface

- **Dates** are `datetime.date` or ISO text. A tenor (`"5Y"`, `"5Y5Y"`, `"3M"`)
  is text and is never read as a date.
- **Rates, spreads and vols are decimals.** 3.75% is `0.0375`, 1bp is
  `0.0001`. Bond prices are per 100.
- **Conventions are named**: `"ACT/360"`, `"6M"`, `"payer"`.
- **In place or new.** `book.add`, `book.extend` and `book.attach_market`
  change the book and return it. `book.under`, `book.reporting_in` and
  `book.scaled` return a new book. Every `market.with_*` returns a new market.
- **Each thing lives in one module.** A product is `hlx.products.<name>`, a
  curve `hlx.curves.<Name>`, a measure `hlx.risk.<class>.<NAME>`.
- **Sign.** A receiver of fixed, and a long bond, have negative DV01. Every
  report row carries its scale (`bp`, `unit`, `pct`, `volpt`): read it.

Two behaviours are silent, so check for them:

- A measure the book cannot answer returns **no rows, not an error**. Compare
  against `book.available_measures()` before reporting "no risk".
- Two trades booked under one id are **two positions**, both valued.

## When a call is refused

Read the message: it names what was wrong and what would have been right.

| Raised | Meaning | Do |
|---|---|---|
| `ValueError` | A name, date, tenor or size the library does not take. The message lists what it does. | Pick from the list. |
| `hlx.MissingMarketInputError` | The market lacks an input. `.kind` and `.key` say which. | Add it, or ask the user for the data. |
| `hlx.MissingMarketInputError` with `.kind` `fixing` and a `.key` such as `US-CPI-U@2026-05-01` | A published inflation print is missing. Earlier versions returned a price. | Ask for the print. Never estimate it. |
| `hlx.SnapshotError` | A data source did not supply everything. `.gaps` lists each one. | Report the gaps by name. |
| `hlx.CalibrationError` | A curve did not solve. | Check the quotes for units (decimals) and order. |
| `KeyError` from `Records` | A column the table does not hold. | Use a listed column. |

`carry_roll` on a market with no quotes to rebuild (neither fetched nor built
from a sheet) raises `ValueError` saying so.

Markets and books saved by an earlier Helixio version do not load. Rebuild them
from the original trades, quotes and fixings.

## What to tell the user

- The valuation date, the horizon, the curves used and where the quotes came
  from. Identify synthetic quotes explicitly.
- The side, and the size as both notional and DV01.
- The unit with every number (`USD`, `per bp`, `bp of DV01`).
- What carry and roll held and assumed (`held()`, `assumed()`).
- A seasoned trade needs the fixings it has accrued: those are market data too.

## References
- [Joint calibration, fitting and volatility models](references/calibration.md)
- [Core curve recipes and windows](references/recipes.md)
- [Dates, schedules and cashflows](references/foundations.md)

- [Public API by module and class](references/api.md)
- [Every worked example by topic](references/examples.md)

Read the one the task needs:

- [references/desk_glossary.md](references/desk_glossary.md): desk terminology and
  the corresponding Helixio calls.
- [references/markets.md](references/markets.md): curves from quotes, fixings,
  FX, vols, credit and inflation curves, several dates, data sources.
- [references/products.md](references/products.md): the index of product
  cards and builders, the template builders, and sizing. One card per
  product, by family:
  [rates](references/products/rates.md), [FX](references/products/fx.md),
  [bonds](references/products/bonds.md),
  [financing and cash](references/products/financing.md),
  [credit](references/products/credit.md),
  [inflation](references/products/inflation.md) and
  [equity](references/products/equity.md).
- [references/market_templates.md](references/market_templates.md): named,
  layered markets on synthetic quotes that the product cards refer to.
- [references/fpml.md](references/fpml.md): which confirmations can be
  booked, what is read and refused, and what the caller supplies.
- [references/risk.md](references/risk.md): measures, portfolios of books by
  desk, carry and roll, cached scenarios, repeated risk, P&L explain and bond analytics.
- [Intraday P&L and listed options](references/intraday.md) covers perpetuals,
  spot holdings and options with an exact expiry.
- [Funding and cash of a perpetual](references/perpetuals.md) covers funding
  rates, accrued funding and replaying a position's events.
- [Exposure and collateral](references/exposure.md) covers settlement,
  whole lots, switching fees, CVA, DVA, FVA and wrong-way risk.

In a checkout of the repository, `examples/python/<group>/<name>.py` holds one
runnable, tested example per product, indexed in `examples/README.md`.
`examples/python/rates/swap_carry_roll.py` is the 10k 5Y5Y request in full.
