# Bond products

Each card follows [the card format](../products.md#how-to-read-a-card). The build blocks
on this page run in order after the setup block and need no market. To value a
trade, compose the named [market template](../market_templates.md) and call
`trade.npv(market)`. All terms and identifiers are illustrative.

## Pricing from terms

Follow `bonds/fixed_rate_bond` for issue and maturity dates, coupon schedule,
day count, face and settlement. Distinguish a supplied clean quote from a
curve valuation. Inspect accrued interest, dirty price and yield at the
same settlement. Report prices per 100 and currency PV separately. For
floating, indexed or callable debt verify fixings, index lags or exercise
dates before selecting the corresponding builder. For futures, check the
delivery basket and exchange conversion factors before interpreting CTD.

For calculations such as yield from a clean price, default an omitted
clean quote to 100.0 per 100 face. Label the assumption with the result.
Use a supplied dirty price on its stated basis. When pricing from a curve,
use the actual model output. If the request calls for a market quote, obtain
it or report the gap.

A bond builder returns a bond with yield-space methods such as `yield_`,
`accrued` and `dirty_price`. Book it with `bond.instrument()`. A bond valued
on a market discounts on the currency's curve plus any spread pinned for it
with `with_security_spread`. With a source that supplies securities,
`market.bond(id)` resolves a bond and its quote from an identifier.

## Setup

```python
import datetime as dt
import helixio as hlx

valuation = dt.date(2026, 11, 2)


def yield_from_clean(bond, settlement, clean_price=None):
    assumed = clean_price is None
    price = 100.0 if assumed else clean_price
    return {
        "clean_per_100": price,
        "assumed_par": assumed,
        "yield": bond.yield_(price, settlement, price_basis="clean"),
    }
```

## Cash bonds

### CallableBond

<!-- generated:start CallableBond -->
**Build.** `product()` reports `CallableBond`. Built from stated terms: no trade template applies to this construction.

```python
bond = hlx.products.fixed_rate_bond("USD", dt.date(2025, 5, 15), dt.date(2035, 5, 15), coupon=0.045,
                                    frequency="semiannual", day_count="ACT/ACT.ICMA")

trade = hlx.products.callable_bond(bond, [{"date": dt.date(2030, 5, 15), "price": 100.0, "kind": "call"},
                                          {"date": dt.date(2032, 5, 15), "price": 100.0, "kind": "call"}])
```

**Market needs.** `discount(USD)`, `hull_white(USD)`

**Market template.** `USD-OIS + HULL-WHITE`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `hull_white(USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `MARKET_VEGA`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `bonds/fixed_rate_bond`, `bonds/callable_bond`, `bonds/spread_measures`, `bonds/bond_quote`

**Notes.** A fixed-rate bond with a call or put schedule. With an empty schedule it is the bullet bond itself,
which is how `fixed_rate_bond(...).instrument()` books. A schedule entry is `{"date": ..., "price": ..., "kind": ...}`
with `kind` `"call"` or `"put"`. The option is exercised on a one-factor Hull-White lattice fitted to
the discount curve, so a bond with a schedule needs the model parameters. The street compares
callables by option-adjusted spread, the flat spread over the curve that reprices the quote on that
lattice, and by yield to worst. Yield, z-spread and DV01 from a clean quote are bullet readings to
maturity.

### ZeroCouponBond

<!-- generated:start ZeroCouponBond -->
**Build.** `product()` reports `ZeroCouponBond`. Built from stated terms: no trade template applies to this construction.

```python
trade = hlx.products.zero_coupon_bond("EUR", 108, valuation, dt.date(2027, 5, 5), face=1_000_000.0, discount_yield=0.0231)
```

**Market needs.** `discount(EUR)`

**Market template.** `EUR-DUAL`

**Recipe.** `EUR` builds `discount(EUR)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `bonds/zero_coupon_bond`

**Notes.** One face payment, quoted on a discount basis: price = 1 - d x days/360 for a euro bill. The second
argument is the calculation method code the security books under, which fixes the yield the market
quotes. The money-market yield and the bond-equivalent yield are restatements of the same price.
Check that the method code you pass is one the library registers for the bill's market.

### FloatingRateNote

<!-- generated:start FloatingRateNote -->
**Build.** `product()` reports `FloatingRateNote`. Built from stated terms: no trade template applies to this construction.

```python
trade = hlx.products.floating_rate_note("EUR-EURIBOR-3M", dt.date(2026, 11, 16), dt.date(2031, 11, 16), quoted_margin=0.0065, face=100.0)
```

**Market needs.** `discount(EUR)`, `projection(EUR-EURIBOR-3M)`

**Market template.** `EUR-DUAL`

**Recipe.** `EUR` builds `discount(EUR)`, `projection(EUR-EURIBOR-3M)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `bonds/floating_rate_note`

**Notes.** Coupons at a term index plus a margin. The running coupon is known from its fixing, so a seasoned note
needs that fixing. Later coupons project on the index curve and discount on the collateral curve.
Quoted clean per 100 with accrued on top. `security_spread=` names a spread curve key so the note
discounts at a pinned spread.

### InflationLinkedBond

<!-- generated:start InflationLinkedBond -->
**Build.** `product()` reports `InflationLinkedBond`. Built from stated terms: no trade template applies to this construction.

```python
trade = hlx.products.inflation_linked_bond(
    "USD", "US-CPI-U", base_index=326.0, real_coupon=0.01625, lag_months=3, frequency="semiannual",
    day_count="ACT/ACT.ICMA", face=100.0, issue=dt.date(2025, 10, 15), maturity=dt.date(2035, 10, 15))
```

**Market needs.** `discount(USD)`, `inflation(US-CPI-U)`

**Market template.** `USD-OIS + INFLATION`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `inflation(US-CPI-U)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `bonds/inflation_linked_bond`

**Notes.** Real coupons and redemption scaled by the index ratio, the reference index over the base index. The
reference reads the index `lag_months` back, interpolated daily between two monthly levels. Each flow
discounts on the nominal curve. Published months come from fixings and later months from the
inflation curve, so the market needs both. `redemption_floor` floors the redemption at par under
deflation. Missing published index levels require
investigation before valuing.

### PaymentInKindBond

<!-- generated:start PaymentInKindBond -->
**Build.** `product()` reports `PaymentInKindBond`. Built from stated terms: no trade template applies to this construction.

```python
trade = hlx.products.payment_in_kind_bond("EUR", dt.date(2025, 5, 15), dt.date(2030, 5, 15), rate=0.095,
                                          frequency="semiannual", day_count="ACT/365.FIXED", face=15e6)
```

**Market needs.** `discount(EUR)`

**Market template.** `EUR-DUAL`

**Recipe.** `EUR` builds `discount(EUR)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `bonds/pik_bond`

**Notes.** A bond whose interest capitalises into the face on each coupon date:
face_after = face_before x (1 + rate x year fraction). There is one accreted redemption at maturity
and no cash coupon. Prices and redemption are per 100 of the original face.

### StructuredNote

<!-- generated:start StructuredNote -->
**Build.** `product()` reports `StructuredNote`. Built from stated terms: no trade template applies to this construction.

```python
target = hlx.Calendar("EUTA")
quarterly = hlx.dates.schedule(dt.date(2026, 11, 6), dt.date(2029, 11, 6), "3M", target)
coupons = hlx.legs.ibor_leg(quarterly, quarterly.payment_dates(0, target), "EUR", notional=8e6,
                            index="EUR-EURIBOR-3M", day_count="ACT/360", spread=0.0060, direction="receive")
trade = hlx.products.structured_note(coupons, face=8e6)
```

**Market needs.** `discount(EUR)`, `projection(EUR-EURIBOR-3M)`

**Market template.** `EUR-DUAL`

**Recipe.** `EUR` builds `discount(EUR)`, `projection(EUR-EURIBOR-3M)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `bonds/structured_note`, `rates/scheduled_products`

**Notes.** Composed coupons from a leg plus a redemption of the face on the last payment date. Coupons project on
their index curves and discount on the collateral curve. An issuer spread pinned with
`with_security_spread` lowers the discounting only, never the projected coupons. A credit-tagged note
is weighted by the issuer's survival and recovers a fraction of the face on default.
`generic_bond`, `cms_rate_bond` and `amortising_cms_rate_bond` book as this product: see
[generic bonds](#generic-bonds) and [CMS settlement](#cms-settlement).

### MortgagePool

<!-- generated:start MortgagePool -->
**Build.** `product()` reports `MortgagePool`. Built from stated terms: no trade template applies to this construction.

```python
trade = hlx.products.mortgage_pool("USD", valuation, original_months=180, remaining_months=162,
                                   original_balance=800_000.0, factor=0.875, wac=0.058, pass_through=0.052,
                                   delay_days=12, psa=125.0)
```

**Market needs.** `discount(USD)`

**Market template.** `USD-OIS`

**Recipe.** `USD` builds `discount(USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `bonds/mortgage_pool`

**Notes.** Supply either annual decimal CPR or PSA percent. The default pool pays monthly.
Set `frequency` to Monthly, BiMonthly, Quarterly, SemiAnnual or Annual. Remaining months must
form whole periods. The loan amortizes at WAC divided by payments per year. Monthly survival
factors multiply within a period. The reported CPR and SMM describe its final month.
For a monthly pool with one extra remaining month, set `same_month=True` to start PSA ages at 1, 1, 2.

Investor interest uses equal periods unless you supply `day_count` for unadjusted accrual dates.
Payment dates move by `delay_days` calendar days, then apply `payment_convention` using
`payment_calendar` (weekends only by default). The default convention leaves dates unadjusted.
`mortgage_scenario` retains these rules when changing speed.

`mortgage_price` returns dirty price per 100 of unpaid principal using monthly compounding
and ACT/365F to payment dates. For a [SIFMA SF](https://www.sifma.org/wp-content/uploads/2017/08/chsf.pdf)
clean quote use a semiannual bond-equivalent yield. Settlement must fall from the first accrual
start up to but excluding the last due date. Only future due dates count. Discount time uses
30/360 to each due date plus contractual delay, ignoring business-day rolls. Accrued interest
uses the pass-through coupon and SF 30/360. Conversion changes compounding alone, so the two
prices can differ even on a coupon date.

```python
bey = hlx.bonds.mortgage_bond_equivalent_yield(0.041)
clean = hlx.bonds.mortgage_sifma_price(trade, valuation, bey)
implied = hlx.bonds.mortgage_sifma_yield(trade, valuation, clean)
assert abs(hlx.bonds.mortgage_monthly_yield(implied) - 0.041) < 1e-11
```

Use `hlx.bonds.mortgage_price_at_oas(pool, curve, spread, volatility=0.01, margin=0.015, response=5.0)`
and `hlx.bonds.mortgage_oas(pool, curve, price, **model)` with identical model inputs.
The curve date is settlement. The recombining normal short-rate tree
fits discount factors at actual payment dates. A node adds response times
the positive part of WAC minus the short rate and margin to baseline CPR,
capped at 100%. Absolute annual rate volatility scales each shock by
√(months per period / 12). The continuous ACT/365F spread discounts payments only. Response
defaults to zero for the original schedule. This is a synthetic refinancing
rule with no burnout or calibration. Regular pool NPV and risk use the
original fixed-speed projection.

Use `hlx.bonds.mortgage_oas_risk(pool, curve, spread, keys=[2.0, 5.0, 10.0], **model)`
for effective duration and convexity at fixed OAS. Each shock refits the tree
and recalculates prepayments. The first row shifts all continuous zero rates.
The optional key rows shift rates at ACT/365F years, linearly interpolating
between keys with constant extrapolation. The final row shifts the refinancing
margin alone to measure prepayment sensitivity. For decimal bump `b` (default
0.0001) and base price `P`, duration is `(down - up)/(2 b P)` and convexity
is `(down + up - 2 P)/(b² P)`. The margin row measures derivatives with
respect to the refinancing quote spread. Keep it separate from curve risk.

Use `hlx.bonds.mortgage_burnout(pool, curve, slow_share=0.3, slow_response=0.5,
response=5.0, spread=0.006, volatility=0.01, margin=0.015)` for a two-cohort
projection. The initial share is measured on the curve date. Both cohorts
use the same base CPR and rate tree. Each carries its own surviving balance.
Fast borrowers refinance earlier, raising the slow share among survivors.
The reported share uses discounted opening balances. Sum `payment_pv` for
the dirty price per 100. Supply `price` in place of `spread` for inversion.
The cohorts are synthetic and apply only to this report.

### LatticeConvertible

<!-- generated:start LatticeConvertible -->
**Build.** `product()` reports `LatticeConvertible`. Built from stated terms: no trade template applies to this construction.

```python
bond = hlx.products.fixed_rate_bond("USD", valuation, dt.date(2030, 11, 2), coupon=0.02,
                                     frequency="semiannual", day_count="30/360")
trade = hlx.products.lattice_convertible(bond, equity="NWND", conversion_ratio=1.0,
    conversion_start=valuation, credit_spread=0.012, steps=256, calls=[("2029-05-02", 105.0)])
```

**Market needs.** `discount(USD)`, `equity_spot(NWND)`, `equity_vol(NWND)`

**Market template.** `USD-OIS + EQUITY`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `equity_spot(NWND)`, `equity_vol(NWND)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `EQUITY_DELTA`, `EQUITY_VEGA`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `bonds/convertible_bond`

**Notes.** The binomial tree uses the continuously compounded maturity zero rate,
constant dividend yield and lognormal volatility at the conversion strike.
The conversion ratio is shares per 100 face. Conversion opens on the first
grid point on or after conversion_start. Dated calls and puts are positive
cash amounts per 100, excluding retained coupons. Cash rights and coupons
snap to the nearest step. Increase steps if rights collide. At each node,
apply the cash right, allow conversion, then add any coupon due. Each child
is discounted one step at the risk-free rate plus the credit spread times
its probability of cash redemption. The spread is an input, with no explicit
default or recovery process. Check convergence by increasing steps.

Book `spreads`, `trigger` and `protection` directly on `lattice_convertible`.
Leave `credit_spread` at zero when booking a schedule. End years run from
the valuation date and one share-price trigger applies to all calls.

Use `hlx.bonds.convertible_risk(trade, curve, spot, volatility,
spreads=[(2.0, 0.01), (6.0, 0.015)], grids=[128, 256, 512])` to compare
grid resolutions under explicit spot and volatility assumptions. Each
spread applies until its ACT/365F end year, with flat extrapolation. The
schedule replaces the trade spread. A positive `trigger` requires the stock
to reach that price on a call date. No trailing-window test applies.
A `protection` fraction reinvests positive continuous dividends in additional
conversion shares from the curve date. Omitted terms inherit the booked values.
Pass `spreads=[]` to select the flat spread, or zero to disable the trigger
or protection for one report. These overrides leave the trade unchanged.

Delta and gamma use symmetric spot bumps (default 1%). Vega and CS01 are
price changes for +0.01 volatility and +0.0001 parallel credit spread.
Examine several grids and bump sizes near exercise boundaries. Discrete
tree gamma can oscillate or vanish between adjacent nodes.

### ConvertibleBond

<!-- generated:start ConvertibleBond -->
**Build.** `product()` reports `ConvertibleBond`. Conventions come from the trade template `USD-CONVERTIBLE`.

```python
trade = hlx.templates.get("USD-CONVERTIBLE").convertible_bond(
    valuation, dt.date(2029, 11, 2), coupon=0.04, equity="NWND", conversion_ratio=1.0)
```

**Market needs.** `discount(USD)`, `equity_spot(NWND)`, `equity_vol(NWND)`

**Market template.** `USD-OIS + EQUITY`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `equity_spot(NWND)`, `equity_vol(NWND)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `EQUITY_DELTA`, `EQUITY_VEGA`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `bonds/convertible_bond`

**Notes.** Semiannual 30/360 coupons on the illustrative USD template. At redemption the holder keeps the last
coupon and receives the greater of principal and the share value. The conversion ratio is shares per
100 of face. The value is the bond's flows discounted on the curve plus a European call struck at the
conversion price, priced by Black-Scholes on the share's forward. Supply discounting, equity spot and
lognormal equity vols. Conversion is at maturity only: there is no early conversion, issuer call or
holder put. The share pays no dividends and there is no issuer credit spread, so the bond floor is
too high for a risky issuer. The market risk report covers curves, the equity spot and
the volatility surface. With the stated builder, construct the underlying fixed-rate bond first. The
note writes no cashflow records.

### CatastropheBond

<!-- generated:start CatastropheBond -->
**Build.** `product()` reports `CatastropheBond`. Conventions come from the trade template `USD-CATASTROPHE`.

```python
trade = hlx.templates.get("USD-CATASTROPHE").catastrophe_bond(
    valuation, dt.date(2029, 11, 2), coupon=0.09, intensity=0.05, loss_fraction=0.6)
```

**Market needs.** `discount(USD)`

**Market template.** `USD-OIS`

**Recipe.** `USD` builds `discount(USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `bonds/catastrophe_bond`

**Notes.** Quarterly ACT/360 coupons on the illustrative USD template. Conditional on no event to date, the
first event permanently reduces each remaining payment by the loss fraction. A payment at ACT/365F
time t from the later of issue and valuation is multiplied by
`1 - loss_fraction * (1 - exp(-intensity * t))`. Event arrivals are independent of rates. Use a nonnegative annual pricing intensity. Intensity
and loss fraction are stated parameters: rebuild with changed values for scenarios. Seasonality,
attachment and exhaustion layers, a second event, reinstatement and issuer credit risk are outside
this model. The note writes no cashflow records.

## Packages

### AssetSwap

<!-- generated:start AssetSwap -->
**Build.** `product()` reports `AssetSwap`. Built from stated terms: no trade template applies to this construction.

```python
bond = hlx.products.fixed_rate_bond("EUR", dt.date(2025, 11, 4), dt.date(2031, 11, 4), coupon=0.0325,
                                    frequency="annual", day_count="ACT/ACT.ICMA", face=10e6)

trade = hlx.products.asset_swap(hlx.products.callable_bond(bond, []), dt.date(2026, 11, 4), "EUR-EURIBOR-3M", "3M",
                                notional=10e6, dirty_price=101.20, spread=0.0050)
```

**Market needs.** `discount(EUR)`, `projection(EUR-EURIBOR-3M)`

**Market template.** `EUR-DUAL`

**Recipe.** `EUR` builds `discount(EUR)`, `projection(EUR-EURIBOR-3M)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `bonds/asset_swap`

**Notes.** A bond packaged with a floating leg. Par-par: the investor pays par whatever the dirty price, the swap
absorbs the difference up front and the floating leg runs on the face. `kind=` selects the proceeds
form, where the floating leg runs on the cash paid. The floating leg rolls back from the bond's
maturity. `par_spread(market)` gives the asset-swap spread. `position="short"` reverses the package.

### CrossCurrencyAssetSwap

<!-- generated:start CrossCurrencyAssetSwap -->
**Build.** `product()` reports `CrossCurrencyAssetSwap`. Built from stated terms: no trade template applies to this construction.

```python
bond = hlx.products.fixed_rate_bond("EUR", dt.date(2025, 11, 4), dt.date(2031, 11, 4), coupon=0.0325,
                                    frequency="annual", day_count="ACT/ACT.ICMA", face=10e6)

trade = hlx.products.asset_swap(hlx.products.callable_bond(bond, []), dt.date(2026, 11, 4), "USD-SOFR", "3M",
                                notional=10e6, dirty_price=101.20, spread=0.0050, fx_rate=1.1437)
```

**Market needs.** `discount(USD)`, `projection(USD-SOFR)`, `foreign_discount(EUR-CSA-USD)`

**Market template.** `EUR-DUAL + FX`

**Recipe.** `EUR-CSA-USD` builds `discount(EUR-CSA-USD)`; `USD` builds `discount(USD)`, `projection(USD-SOFR)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `FX_DELTA`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `bonds/asset_swap`

**Notes.** The same package with the floating leg in another currency: `asset_swap` books this product when the
floating index is in a different currency from the bond and `fx_rate` gives the contract rate. The
face converts at the contract rate. The package values in the floating currency and reads the bond
currency's curve under that collateral, so the market needs the collateral-pair curve and the FX
spot.

### RepackNote

<!-- generated:start RepackNote -->
**Build.** `product()` reports `RepackNote`. Built from stated terms: no trade template applies to this construction.

```python
bond = hlx.products.fixed_rate_bond("EUR", dt.date(2025, 11, 4), dt.date(2031, 11, 4), coupon=0.0325,
                                    frequency="annual", day_count="ACT/ACT.ICMA", face=10e6)

swap = hlx.products.asset_swap(hlx.products.callable_bond(bond, []), dt.date(2026, 11, 4), "EUR-EURIBOR-3M", "3M",
                               notional=10e6, dirty_price=100.0, spread=0.0065)
trade = hlx.products.repack_note(swap, "EXAMPLECO/SeniorUnSec/MM14/EUR", notional=10e6)
```

**Market needs.** `discount(EUR)`, `projection(EUR-EURIBOR-3M)`, `credit_entity(EXAMPLECO/SeniorUnSec/MM14/EUR)`, `market_recovery(true)`, `hull_white(EUR)`

**Market template.** `EUR-DUAL + HULL-WHITE + CREDIT`

**Recipe.** `EUR` builds `discount(EUR)`, `projection(EUR-EURIBOR-3M)`. Bound by the template outside a recipe: `credit_entity(EXAMPLECO/SeniorUnSec/MM14/EUR)`, `market_recovery(true)`, `hull_white(EUR)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `MARKET_VEGA`, `CS01`, `CS01_BUCKETED`, `CS01_BY_CURVE`, `RECOVERY01`, `RECOVERY_BUMPED`, `RECOVERY_QUOTE_HELD`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `bonds/repack_note`

**Notes.** A single-asset repackaging: an asset swap held in a vehicle with recourse limited to the collateral.
`repack_role` selects the bank or the noteholder side. The gap risk is charged on the floating reset
dates as the issuer's default probability over the period times the swap exposure expected at
default, read under one-factor Hull-White. The market needs the issuer's credit curve and the model
parameters. The closed form refuses a valuation trigger: only the Monte Carlo simulation in
`hlx.credit` prices one, and it alone handles a cross-currency note and stochastic recovery.

## Bond derivatives

### BondOption

<!-- generated:start BondOption -->
**Build.** `product()` reports `BondOption`. Built from stated terms: no trade template applies to this construction.

```python
bond = hlx.products.fixed_rate_bond("USD", dt.date(2025, 5, 15), dt.date(2035, 5, 15), coupon=0.045,
                                    frequency="semiannual", day_count="ACT/ACT.ICMA")

trade = hlx.products.bond_option(bond, dt.date(2027, 5, 3), strike=99.50, kind="call")
```

**Market needs.** `discount(USD)`, `bond_yield_vol(USD)`

**Market template.** `USD-OIS + BOND-REPO`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `bond_yield_vol(USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `VEGA`, `VEGA_LADDER`
<!-- generated:end -->

**FpML.** Read from [`bondOption`](../fpml.md#bondoption).

**Example.** `bonds/bond_option`

**Notes.** A European option on a cash bond. Strikes are clean per 100 and the cash paid at exercise is the
strike plus accrued on the exercise settlement date. The default engine prices Black on the forward
dirty price, with price volatility derived from the bond yield vol surface, forward duration and
forward yield or price according to the surface convention. `engine="hull_white"` prices the bond as
a portfolio of zero-coupon options under the model instead. Expiry time is ACT/365 Fixed.

### BondFuturePosition

<!-- generated:start BondFuturePosition -->
**Build.** `product()` reports `BondFuturePosition`. Built from stated terms: no trade template applies to this construction.

```python
delivery_month, delivery = dt.date(2027, 3, 1), dt.date(2027, 3, 31)
terms = {"A": (dt.date(2023, 11, 15), dt.date(2033, 11, 15), 0.04125),
         "B": (dt.date(2024, 8, 15), dt.date(2034, 8, 15), 0.03625)}
basket = []
for key, (issue, maturity, coupon) in terms.items():
    note = hlx.products.fixed_rate_bond("USD", issue, maturity, coupon=coupon, frequency="semiannual",
                                        day_count="ACT/ACT.ICMA")
    factor = hlx.products.cme_conversion_factor(coupon, maturity, delivery_month, rounding="quarter")
    basket.append({"bond": note, "conversion_factor": factor, "key": key})
future = hlx.products.bond_future(delivery, basket)
trade = hlx.products.bond_future_position(future, contracts=100.0, contract_size=100_000.0, traded_price=112.50)
```

**Market needs.** `discount(USD)`, `repo_basket(A)`, `repo_basket(USD)`, `repo_basket(B)`

**Market template.** `USD-OIS + BOND-REPO`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `repo_basket(A)`, `repo_basket(USD)`, `repo_basket(B)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `REPO01`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `bonds/bond_future`

**Notes.** Contracts held in a future on a deliverable basket. `bond_future` takes the delivery date and one
`(bond, conversion_factor, key)` per deliverable. The position values off the cheapest to deliver's
forward on the repo curve and is undiscounted, because it is margined daily. The conversion factor
functions give each exchange's factor: they are numbers, not trades. Exchange calendars are not
modelled, so delivery dates are stated and not derived. Check the basket and the factors before
reading the cheapest to deliver.

### BondFutureOption

<!-- generated:start BondFutureOption -->
**Build.** `product()` reports `BondFutureOption`. Built from stated terms: no trade template applies to this construction.

```python
trade = hlx.products.bond_future_option("CBOT-ZN-2027-03", dt.date(2027, 2, 19), strike=112.50, currency="USD",
                                        premium_style="futures_style")
```

**Market needs.** `discount(USD)`, `future_price(CBOT-ZN-2027-03)`, `future_option_vol(CBOT-ZN-2027-03)`

**Market template.** `USD-OIS + BOND-REPO`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `future_price(CBOT-ZN-2027-03)`, `future_option_vol(CBOT-ZN-2027-03)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `VEGA`, `VEGA_LADDER`, `FUTURE_DELTA`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `bonds/bond_future_option`

**Notes.** An option on a listed bond future, identified by a contract code. It values off the quoted futures
price pinned with `with_future_price` and a vol from `with_future_option_vols`. With premium paid up
front the value is Black-76 discounted to expiry with an early-exercise premium by
Barone-Adesi-Whaley. With `premium_style="futures_style"` the value is undiscounted and early
exercise adds nothing. `bond_future_option_from_template` and
`weekly_bond_future_option_from_template` date the option from an exchange template. Its futures
delta does not net with a futures position's curve delta. The surface is read sticky-strike with no
smile model.

## Generic bonds

Use `generic_bond` on an IRS template in the bond currency with a received
leg. The builder orders payments. Without `face`, each change of coupon
notional generates a principal exchange on the earlier payment date. An
increase draws funds and therefore gives the holder a negative payment.
The last payment returns the remaining principal. With `face`, supply all
payments including redemptions explicitly. For a redemption-only bond use
a leg containing one `hlx.legs.redemption`. Amounts are in currency units.

Use `issue_date` before the first payment, `settlement_days` and `ex_days`
in template business days. Set `include_today=True` to include valuation-day
payments in NPV. A positive `compounds_per_year` converts annual fixed rates
to equivalent simple coupon rates for the supplied accruals. The effective
rates appear in the cashflows. The reporting methods are

- `bond_status(trade_date)` for settlement, remaining face, previous and next
  payment dates and fixed rates. Missing rates are NaN.
- `cashflow_records(market)` for the contractual flows including principal.
- `bond_settlement(market, settlement)` for accrued, clean and dirty prices
  per 100 outstanding and the cash settlement amount. Settlement excludes
  payments on the settlement date and coupons already detached. Supply
  either `yield_` or `clean_price` for conversion.

## CMS settlement

Build the received leg with `hlx.legs.cms_leg`. Pass a scalar face for a
bullet or a nonincreasing vector for amortization. The strip accepts vectors
of gearings and spreads. Set a cap or floor on the leg before building the
note. `leg.with_cms_fixing(in_arrears=True, fixing_days=2)` observes two
business days before each period end. The default observes relative to the
start using the index lag. Projected coupons require a swaption surface.

`bond.cms_bond_settlement(market, settlement)` excludes payments on or before
settlement. It reports outstanding face, cash settlement value, clean and
dirty prices and accrued interest per 100 outstanding. The yield calculation
holds projected coupon amounts fixed. It defaults to annual compounding and
ACT/365 Fixed. Set `yield_convention` and `day_count` for another quote basis.
Pass either `clean_price` or `yield_` to invert a quote. The curve value is
always available as `model_dirty_price`.
