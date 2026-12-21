---
name: helixio
description: Install Helixio, navigate Python documentation, diagnose setup, discover recipes, price and risk fixed-income trades with the helixio Python library (`import helixio as hlx`), from desk requests such as "price 10k usd sofr 5y5y, roll and carry 3m", "5y vs 10y zaronia" or "10k SAGB 10Y vs 10y swap". Covers building a market from quotes, booking swaps, bonds, FX, credit, inflation, equity and options, sizing by DV01, and reporting NPV, DV01, ladders, carry and roll, scenarios, P&L explain, exposure, collateral and wrong-way risk. Use when code imports helixio, or when the user asks to price, value, size, hedge, carry or risk a rates, FX, credit or bond trade and helixio is installed or available to install.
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


```sh
python -c "import helixio as hlx; print(hlx.__version__)"
```

If the import fails, install the pinned release from PyPI. It needs Python
3.12+. Wheels cover Linux, macOS and Windows; on another platform pip builds
from source and needs a Rust toolchain (1.100+).

```sh
python -m pip install helixio==0.2.0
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

## Desk request to calls

| The desk says | The call |
|---|---|
| price X at mid, "where is X" | `template.swap(date).with_maturity("5Y5Y").at_par(market)`, then `.par_rate(market)` |
| confirmed 10k DV01 of X | `book.add(id, instrument, dv01=10_000)` |
| DV01, risk, ladder | `book.report([hlx.risk.rates.DV01, hlx.risk.rates.PAR_LADDER])` |
| carry and roll for N months | `book.carry_roll("3M")`, `book.carry_roll_by_trade("3M")` |
| "5y vs 10y", 5s10s, fly | two or three `par_rate` reads, differenced in bp |
| what if rates +25 | `book.under(hlx.Scenario("+25bp").shift(...))` |
| repeated risk or independent shocks | `hlx.RiskPool(book)` or `hlx.BookCache(book, base)` |
| EE, ENE, PFE or valuation adjustments | `hlx.ExposureProfile(times, paths)` for one netting set |
| margin, eligible assets or switching fees | `hlx.MarginAgreement`, `hlx.CollateralPath`, `hlx.CollateralAsset`, `hlx.CollateralBasket` |
| P&L since yesterday | `book.explain_pnl(d1, d2)`, or `hlx.risk.explain_pnl(book, before, after)` |
| risk or P&L by desk, book, location | `hlx.Portfolio(books, market=market).report(measures, by="desk")`, `.explain_pnl(d1, d2, by="desk")` |
| a bond's yield, spread, DV01 | `bond.yield_(...)`, `hlx.bonds.z_spread(...)`, `market.bond(id)` |
| the 10Y SAGB, the current 10Y | `market.bond("ZAR-GOVT-10Y")` with a source that supplies benchmark bonds |

## Worked example: "Price 10k usd sofr 5y5y, calculate roll and carry for the next 3mths"

```python
import datetime as dt
import json
import helixio as hlx

valuation = dt.date(2026, 11, 20)

# Illustrative SOFR OIS mids, made up for this example: not market data.
sheet = {"USD-SOFR-OIS": {"1Y": 0.0372, "2Y": 0.0362, "3Y": 0.0361,
                          "5Y": 0.0368, "10Y": 0.0389, "30Y": 0.0405}}
market = hlx.MarketContext(valuation).with_recipe_quotes("USD", sheet)

# "usd sofr" is the template; "5y5y" a 5Y swap 5Y forward; assume receiver confirmed.
sofr = hlx.templates.get("USD-SOFR-OIS")
fwd = sofr.swap(valuation).with_maturity("5Y5Y").at_par(market)
par = fwd.par_rate(market)

# "10k" is DV01: the book solves the quantity.
book = hlx.Book(market=market).add("REC-5Y5Y", fwd, dv01=10_000)
dv01 = book.report([hlx.risk.rates.DV01]).where(measure="DV01").one("value")

# Carry and roll to three months on this market alone.
cr = book.carry_roll("3M")
print(f"5Y5Y mid {par:.4%}; DV01 {dv01:,.0f} per bp (receiver)")
print(cr.records())        # leg, value (USD), bp of DV01: cash, carry, roll, total
assert abs(abs(dv01) - 10_000) < 0.01
assert cr.amount("total") == cr.amount("cash") + cr.amount("carry") + cr.amount("roll")
```

What the four legs mean, and what to say about them:

- `cash`: what is paid between today and the horizon. A bond that trades
  ex-dividend (a SAGB, a gilt) also counts a coupon it has gone ex by the
  horizon, which its holder is still owed.
- `carry`: the value with **forwards realised** (today's curves read forward to
  the horizon) less today's. A forward starter at par carries about nothing.
- `roll`: the value on a **static curve** (today's quotes rebuilt at the
  horizon) less the forwards-realised value. This is "rolling down the curve".
- `total`: the three summed. `bp` is each leg over the book's DV01.

A bullet bond carries at **constant yield** instead: coupon income and pull to
par at today's yield, less funding at the market's repo curve, or at the
discount curve plus `repo_spread` (15bp by default) where none is held. Read
`cr.assumed()` and `cr.held()` and repeat them in the answer.

## Worked example: "price 5y vs 10y zaronia"

"5y vs 10y" is a curve spread: the 10Y par rate less the 5Y, in bp, on one
index. Both rates come from the library; the spread is only their difference.

```python
# Illustrative ZARONIA OIS mids, made up for this example: not market data.
zar_sheet = {"ZAR-ZARONIA-OIS": {"1Y": 0.0705, "2Y": 0.0690, "3Y": 0.0695,
                                 "5Y": 0.0720, "7Y": 0.0750, "10Y": 0.0790,
                                 "20Y": 0.0850}}
zar = hlx.MarketContext(valuation).with_recipe_quotes("ZAR", zar_sheet)
zaronia = hlx.templates.get("ZAR-ZARONIA-OIS")
pars = {t: zaronia.swap(valuation).with_maturity(t).at_par(zar).par_rate(zar) for t in ("5Y", "10Y")}
spread_bp = (pars["10Y"] - pars["5Y"]) * 1e4
print(f"ZARONIA 5Y {pars['5Y']:.4%}, 10Y {pars['10Y']:.4%}: 5s10s {spread_bp:+.1f}bp")
```

An example with confirmed per-leg DV01 ("10k 5s10s steepener") is two legs, each added with
`dv01=10_000`: receive the 5Y, pay the 10Y. A fly is 2 × belly less the wings.

## Worked example: "Create 10k SAGB 10Y vs 10y swap attached to a portfolio, calculate carry for the next 3 mth"

"Attached to a portfolio" is the in-session `Book`. "SAGB 10Y vs 10y swap" is
a long bond against a payer swap of the same tenor, each sized to 10k DV01. The
ZAR swap that SAGB spreads are quoted against is 3M JIBAR ("vs zaronia" would
be the OIS instead).

If the configured source provides benchmark bonds, resolve the current benchmark with
`market.bond("ZAR-GOVT-10Y").bond.instrument()`. A tenor the benchmark curve
does not hold that day is refused with the tenors it does hold: offer those and
ask. With no source, ask which SAGB, or book one from stated terms as below.

helixio's ZAR recipe builds ZARONIA alone; the JIBAR projection curve needs a
recipe of your own, stated as data and supplied as a source supplies one:

```python
# Illustrative ZARONIA and JIBAR mids, and R2037's terms from its prospectus,
# used here without a source: not market data.
jibar = hlx.templates.get("ZAR-JIBAR-3M-IRS")
zar_recipe = hlx.curves.RecipeSpec(
    "ZAR", "ZAR", [("swaps", "ZAR-ZARONIA-OIS")],
    {"ZARONIA": "telescoping", "JIBAR": "ZAR-JIBAR-3M-IRS"},
)

class StatedRecipes:
    def recipes(self, ask):
        return [zar_recipe]

swap_sheet = {**zar_sheet, "ZAR-JIBAR-3M-IRS": {"1Y": 0.0725, "2Y": 0.0712, "5Y": 0.0745,
                                                "10Y": 0.0815, "20Y": 0.0870}}
needs_jibar = hlx.Book([("probe", jibar.swap(valuation).with_maturity("10Y").with_fixed_rate(0.08).build(), 1.0)])
# First check that the core overnight market lacks the term projection.
probe = needs_jibar.trades()[0][1]
try:
    probe.npv(zar)
except hlx.MissingMarketInputError as error:
    assert "projection(ZAR-JIBAR-3M)" in str(error)
else:
    raise AssertionError("Check whether core ZAR recipe coverage has changed")
zar_market = (hlx.MarketContext(valuation)
              .with_recipes_from(needs_jibar, StatedRecipes())
              .with_recipe_quotes("ZAR", swap_sheet))

assert ("projection", "ZAR-JIBAR-3M") in zar_market.contents()
print("Synthetic ZAR PV after adding JIBAR", probe.npv(zar_market))

r2037 = hlx.products.fixed_rate_bond("ZAR", dt.date(2013, 1, 31), dt.date(2037, 1, 31),
                                     coupon=0.085, frequency=hlx.dates.Frequency.SemiAnnual, day_count=hlx.dates.DayCountFraction.Act365Fixed)
pay_10y = jibar.swap(valuation).with_maturity("10Y").with_side(hlx.products.Side.Payer).at_par(zar_market)

package = (hlx.Book(market=zar_market)
           .add("SAGB-10Y", r2037.instrument(), dv01=10_000)
           .add("PAY-10Y", pay_10y, dv01=10_000))
carry = package.carry_roll("3M")
print(package.carry_roll_by_trade("3M"))    # each leg's cash, carry, roll, total, in ZAR and bp
print(carry.records())                         # the package: bp is empty, its DV01 nets to nothing
print("assumed:", carry.assumed())          # ['repo(ZAR) = discount(ZAR) + 15bp flat']
assert carry.bp(hlx.risk.CarryRollLeg.Total) is None
```

Say in the answer: the bond and swap each at 10k DV01, the package's carry in
ZAR, the repo assumption (`assumed()`), and that the quotes were illustrative.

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

## Reading results

Every table is a `Records`. Narrow it before reading:

```python
report = book.report([hlx.risk.NPV, hlx.risk.rates.DV01])
report.columns                               # ['measure', 'label', 'value', 'scale', 'curve', 'date']
report.where(measure="DV01").one("value")    # one cell of a one-row table
cr.records().to_map("leg", "value")             # {'cash': ..., 'carry': ..., 'roll': ..., 'total': ...}
payload = json.dumps(report.to_records(), default=str)   # dates need a default
```

## When a call is refused

Read the message: it names what was wrong and what would have been right.

| Raised | Meaning | Do |
|---|---|---|
| `ValueError` | A name, date, tenor or size the library does not take. The message lists what it does. | Pick from the list. |
| `hlx.MissingMarketInputError` | The market lacks an input. `.kind` and `.key` say which. | Add it, or ask the user for the data. |
| `hlx.SnapshotError` | A data source did not supply everything. `.gaps` lists each one. | Report the gaps by name. |
| `hlx.CalibrationError` | A curve did not solve. | Check the quotes for units (decimals) and order. |
| `KeyError` from `Records` | A column the table does not hold. | Use a listed column. |

`carry_roll` on a market with no quotes to rebuild (neither fetched nor built
from a sheet) raises `ValueError` saying so.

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
- [Exposure and collateral](references/exposure.md) covers settlement,
  whole lots, switching fees, CVA, DVA, FVA and wrong-way risk.

In a checkout of the repository, `examples/python/<group>/<name>.py` holds one
runnable, tested example per product, indexed in `examples/README.md`.
`examples/python/rates/swap_carry_roll.py` is the 10k 5Y5Y request in full.
