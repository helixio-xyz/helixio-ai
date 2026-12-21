# Building a market

A `MarketContext` is a dated set of inputs. Every `with_*` returns a new market
and leaves the receiver as it was. `market.contents()` lists what one holds as
`(kind, key)` pairs, the same spelling a `MissingMarketInputError` names.

For a complete market to start from, use a named
[market template](market_templates.md): a base of curves plus layers for
vols, model parameters, FX, credit, inflation, bond financing and equity.
Each [product card](products.md) names the composition that values it. This
page explains the inputs one at a time.

## Curves from a quote sheet

A recipe knows which curves a collateral key needs and which templates quote
them. One call solves them all:

```python
import datetime as dt
import helixio as hlx

valuation = dt.date(2026, 11, 2)
usd_sheet = {"USD-SOFR-OIS": {"1Y": 0.0372, "2Y": 0.0362, "3Y": 0.0361,
                              "5Y": 0.0368, "10Y": 0.0389, "30Y": 0.0405}}
market = hlx.MarketContext(valuation).with_recipe_quotes("USD", usd_sheet)

market.contents()                       # [('discount', 'USD'), ('projection', 'USD-SOFR')]
curve = market.curve("discount(USD)")
curve.discount(dt.date(2031, 11, 4))    # a discount factor
```

- `hlx.MarketContext(date).recipes()` lists every recipe: key, curve, role and
  the template whose quotes solve each segment. Keys are a currency (`"USD"`,
  `"EUR"`, `"GBP"`) or a collateral pair (`"EUR-CSA-USD"`).
- A locator is what that market quotes by: a tenor (`"5Y"`), a futures code
  (`"SEP27"`), or a meeting window.
- A template the recipe does not list raises `ValueError` naming those it does.
- To inspect or edit the calibration instruments before solving:
  `calibration_instruments = base.recipe_calibration_instruments("USD", sheet)` then `base.with_curve_helpers(calibration_instruments)`.

A pillar is a date on the curve. Each calibration instrument pairs an underlying
instrument with its quote. Par and spread quotes target zero present value.
For a priced instrument, compare its value at settlement with
`quote * money_per_quote`. A quote of 98 and a factor of 10 imply a target of 980.

Without a recipe, calibrate and pin by hand:

```python
calibration_instruments = hlx.calibration.par_calibration_instruments("USD-SOFR-OIS", valuation, usd_sheet["USD-SOFR-OIS"])
solved = hlx.calibration.curve(valuation, calibration_instruments).curve()
by_hand = (hlx.MarketContext(valuation)
           .with_discount("USD", solved)
           .with_projection("USD-SOFR", solved))
```

A curve pinned by `with_discount` retains its calibration instruments, so par
measures (`PAR_DV01`, `PAR_LADDER`) still work. A curve built from raw pillars
(`hlx.curves.DiscountCurve(date, pillars)`) has no calibration instruments, so par measures raise
`hlx.NoLadderError`.

## Fixings

Prints are `(index, date, rate)`. A trade that has started accruing needs the
prints since its first accrual day:

```python
prints = [("USD-SOFR", dt.date(2026, 10, 29), 0.0394),
          ("USD-SOFR", dt.date(2026, 10, 30), 0.0395)]
market = market.with_fixings(prints)
market.fixing("USD-SOFR", dt.date(2026, 10, 30))    # 0.0395
```

An overnight rate is published the next business morning, so a close holds
every print except its own day's. Price-index levels go in the same way:
`("US-CPI-U", date(2026, 9, 1), level)`.

## FX

Spots are `(base, quote, rate)`. A book in several currencies needs them to
report in one. `fx_rate_today` carries spot back to today and so also needs
both currencies' discount curves:

```python
market = market.with_fx_rates([("EUR", "USD", 1.0850)])
market.fx_rate("EUR", "USD")               # 1.085, the spot as pinned
```

## Other inputs

Each has a `with_*` binder and a reader of the same name. Check
`help(hlx.MarketContext.<binder>)` for the shape it takes. The layers in
[market templates](market_templates.md) show each binder in a runnable block.

| Input | Binder | Built from |
|---|---|---|
| Swaption vols | `with_swaption_vols(ccy, surface)` | `hlx.vols.RateVolSurface(expiries, tenors, rows, "normal")` |
| Cap/floor vols | `with_cap_vols` | `hlx.vols` |
| FX vols | `with_fx_vols(surface)` | `hlx.vols.FxVolSurface(base, quote, date, smiles)` |
| Hull-White | `with_hull_white(ccy, mean_reversion, sigma)` | two numbers, or `hlx.calibration.hull_white` |
| Credit curve | `with_credit_curve(key, survival, recovery=...)` | `hlx.calibration.survival(...)`, `hlx.curves.SurvivalCurve.flat_hazard(date, h)` |
| Inflation curve | `with_inflation_curve(index, curve)` | `hlx.calibration.inflation(...)` |
| Bond spread | `with_security_spread(id, spread_curve)` | `hlx.curves.SpreadCurve.flat(date, z)` |
| Repo | `with_repo_curve`, `with_repo_spread` | `hlx.curves` |
| Equity | `with_equity_spot`, `with_equity_vols` | quotes |
| Futures price | `with_future_price` | a quoted price |

Rate volatility grids interpolate total variance across expiries by default.
Use `linear = grid.with_linear_volatility(True)` to interpolate volatility directly.
The original grid stays unchanged. Both rules extrapolate flat volatility.
The choice applies to a matrix, smile or cube and survives a market snapshot.

For a SABR fit, `hlx.vols.SabrSpec("hagan_normal", 0.5, 0.0, vega_weighted=False)`
gives each strike equal weight in the fit, RMS diagnostic and quote sensitivities.
The default uses normalized quote vegas. This setting leaves interpolation of
the fitted SABR parameters unchanged.

Set `interpolate_alpha=True` on `SabrSpec` to interpolate alpha, rho and nu.
The fit keeps each node's calibration forward fixed when inferring alpha.
For a surface built from parameters, call `surface.with_alpha_interpolation(forwards)`
with a row per expiry and column per tenor. Queries clamp parameters at the
grid edges and evaluate the smile at the requested expiry and forward.
`node_parameters` still reports the interpolated ATM volatility, rho and nu.
Use `vol` to read the resulting smile. The default implies alpha from the
interpolated ATM volatility at the query forward. See `calibration/sabr` for both readings.

A credit key is `ENTITY/SENIORITY/DOCCLAUSE/CCY`, for example
`"NORTHWIND/SeniorUnSec/XR14/USD"`.

## Several dates

A market can hold more than one day. `on(date)` moves to another date and keeps
the snapshots it has. A book reads any held date with `as_of=`:

```python
next_day = dt.date(2026, 11, 3)
moved = {t: {k: v + 0.0001 for k, v in q.items()} for t, q in usd_sheet.items()}
two_days = market.on(next_day).with_recipe_quotes("USD", moved)
two_days.dates()                         # [date(2026, 11, 2), date(2026, 11, 3)]
```

A date the market holds no snapshot for raises `hlx.PricingError` naming it.

## A data source

Anything with `fetch(demand, as_of)` is a source. The market works out what a
book needs (`market.demand(book)`), asks once, and builds the snapshot. An
incomplete answer raises `hlx.SnapshotError` whose `gaps` names every missing
input at once. Attach one with `market.with_data_source(source)` or, process
wide, `hlx.set_data_source(source)`. See
`examples/python/foundations/the_dated_market.py`, step 5.

A fetch fills only what the market lacks, so an input it holds is never asked
again. `market.refresh()` returns the market with every input it fetched at its
date asked again and rebuilt; `book.refresh_market_data(as_of=...)` and
`portfolio.refresh_market_data(as_of=...)` do the same in place. An input pinned
after it was fetched is neither asked nor replaced, and a refusal leaves the
market as it was. A source that keeps its answers adds
`refresh(demand, as_of)`, and `refresh_securities(ask)` beside
`securities(ask)`, each returning what its counterpart returns; a refresh calls
those where the source has them and `fetch` and `securities` otherwise. A
plain fetch never calls them.

For recorded or live market data, consult the configured source’s mapping
from Helixio keys to instrument identifiers. Check the observation date and
the quote units before using its response.

A market built with `with_recipe_quotes` keeps the sheet as its quotes, as a
fetched market keeps what it fetched, so `book.carry_roll(...)` can rebuild it
at a later date with no source. Hand-pinned curves carry no quotes to rebuild.

A recipe of your own, such as a JIBAR projection that no shipped recipe
builds, is stated as `hlx.curves.RecipeSpec(key, currency, discount,
projection)` and supplied through `market.with_recipes_from(book, source)` by
any object with `recipes(ask)`, as a data source supplies its own.

## Diagnose the synthetic USD sheet

Run this after the USD sheet above. Inspect the actual contract's demand,
including known resets. Quote rates are decimals, while futures prices and
FX points must follow the specific template. Inspect dropped quotes when
segments overlap. A successful solve alone does not establish coverage.

```python
probe = hlx.templates.get("USD-SOFR-OIS").swap(valuation).with_maturity("5Y").at_par(market)
print(probe.market_data_needs(), probe.fixings_needed(valuation))
assert abs(probe.npv(market)) < 1e-5
print(market.dropped_quotes())
```

Use [the core recipe table](recipes.md) for built-in roles. Check an attached
source's mapping separately. Source overrides can change both the templates
and which projections are available.

## Projection and collateral are separate choices

The ZAR example in SKILL.md demonstrates a missing JIBAR projection and
rebuilds the market with a custom recipe. A different collateral currency
changes the discount key even when the projected index stays the same.
In the synthetic USD market, add an illustrative collateral spread and
verify that the original market remains unchanged.

```python
draft = hlx.templates.get("USD-SOFR-OIS").swap(valuation).with_maturity("5Y").with_fixed_rate(0.04)
cross = market.curve("discount(USD)").with_zero_spread(0.001, hlx.dates.DayCountFraction.Act365Fixed)
secured = market.with_discount("USD", cross, collateral="EUR")
assert ("discount", "USD-CSA-EUR") not in market.contents()
assert draft.with_csa("EUR").build().npv(secured) == draft.with_discount_key("USD-CSA-EUR").build().npv(secured)
```

Compare `collateral/csa_discounting`, `collateral/counterparty_csa` and
`collateral/cross_currency_csa` for direct, counterparty and multi-currency
cases. Confirm the agreement before changing a discount key.

## Conventions not yet confirmed

A registry row records what a published source states. Where no source
states a field, the row carries the usual market reading and says so in the
source beside it. Confirm these fields against your own documentation before
relying on them, and override a template where your terms differ.

| Row | Field not confirmed |
|---|---|
| `PLN-POLSTR` | one-day publication lag |
| `COP-IBR` | publication lag of zero |
| `CZK-PRIBOR-6M` | day count and fixing lag, taken from the 3M row |
| `HUF-BUBOR-6M` | ACT/360 and the two-day fixing lag |
| `PLN-WIBOR-3M` | ACT/365F and the two-day fixing lag |
| `MYR-KLIBOR-3M` | day count and same-day fixing |
| `TRY-TLREF-6M` | every field; it carries bond statics and no swap projects off it |
| `TRY-TLREF-OIS` | every field |
| `JPY-TONA-OIS` | end-of-month rule |
| `NZD-NZIONA-OIS` | the anniversary-day calendar rule from 2026 |
| `ILS-SHIR-OIS`, `SGD-SORA-OIS` | spot lag |
| `INR-MIBOR-OIS` | payment lag |
| `ZAR-ZARONIA-OIS` | all terms follow a working draft |
| `BRL-CDI-NDS` | effective date two days after trade |
| `THB-THOR-NDS` | frequency and lags of a new trade |
| `MYR-KLIBOR-NDS` | frequency, day count, spot lag, rolling and FX fixing lag |
| `ARS`, `AZN`, `COP`, `PEN`, `RUB` and `UAH` NDF templates | fixing lag, set to the 1998 definitions' default |
| every NDF template | spot lag of two days and the tenor roll, which are market practice |

No template exists for an IDR or PHP non-deliverable swap, because no
published source states its floating index.

