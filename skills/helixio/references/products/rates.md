# Rates products

Each card follows [the card format](../products.md#how-to-read-a-card). The build blocks
on this page run in order after the setup block and need no market. To value a
trade, compose the named [market template](../market_templates.md) and call
`trade.npv(market)`. All terms and identifiers are illustrative.

## Pricing from terms

Establish the as-of date, source, direction, unit of size, settlement terms,
collateral and reporting currency first. In `rates/interest_rate_swap`, select
EUR-EURIBOR-3M-IRS and compare its conventions with the confirmation. Supply
the EUR discount and EURIBOR projection inputs, plus known resets. Use at_par
for a new mid-market coupon. Preserve the original fixed coupon for an existing
contract. Inspect both legs and compare base NPV in EUR with a signed
one-basis-point move. An OIS-only curve is insufficient for an independent
EURIBOR projection. For swaptions check exercise style, expiry, underlying
tenor and volatility convention. A callable structure needs its model
parameters as well.

## Setup

```python
import datetime as dt
import helixio as hlx

valuation = dt.date(2026, 11, 2)
```

## Swaps and linear rates

### VanillaSwap

<!-- generated:start VanillaSwap -->
**Build.** `product()` reports `VanillaSwap`. Conventions come from the trade template `EUR-EURIBOR-3M-IRS`.

```python
trade = (hlx.templates.get("EUR-EURIBOR-3M-IRS").swap(valuation)
         .with_maturity("5Y").with_notional(50e6).with_fixed_rate(0.0265).with_side("payer").build())
```

**Market needs.** `discount(EUR)`, `projection(EUR-EURIBOR-3M)`

**Market template.** `EUR-DUAL`

**Recipe.** `EUR` builds `discount(EUR)`, `projection(EUR-EURIBOR-3M)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** Read from [`swap`](../fpml.md#swap).

**Example.** `rates/interest_rate_swap`, `rates/forward_starting_swap`, `rates/non_deliverable_swaps`

**Notes.** Fixed against a term index on the template's conventions: calendar, frequencies, day counts, fixing and
payment lags. The index projects on its own curve and cashflows discount on the collateral curve, so a
term index needs a projection an OIS-only market does not hold. A seasoned swap needs the fixings its
running coupon has set. Non-deliverable swaps from an NDS template book as this product, value in the
settlement currency and read the local currency's curve under that collateral.
`nonstandard_swap`, `periodic_cpi_swap`, `multiple_reset_swap` and `swap_from_legs` also book as this
product: see [scheduled builders](#scheduled-swaps-and-exercise).

### OvernightIndexedSwap

<!-- generated:start OvernightIndexedSwap -->
**Build.** `product()` reports `OvernightIndexedSwap`. Conventions come from the trade template `USD-SOFR-OIS`.

```python
trade = (hlx.templates.get("USD-SOFR-OIS").swap(valuation)
         .with_maturity("5Y").with_notional(40e6).with_fixed_rate(0.0375).with_side("payer").build())
```

**Market needs.** `discount(USD)`, `projection(USD-SOFR)`

**Market template.** `USD-OIS`

**Recipe.** `USD` builds `discount(USD)`, `projection(USD-SOFR)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** Read from [`swap`](../fpml.md#swap).

**Example.** `rates/overnight_indexed_swap`, `rates/swap_carry_roll`, `rates/overnight_settlement`

**Notes.** Fixed against a compounded overnight index. The floating coupon compounds the daily prints over the
period and each print is published the next business morning, so a close holds every print except its
own day's. One curve both discounts and projects under same-currency collateral. `meeting_ois` builds
the meeting-dated form. Margins, daily spread compounding and rate rounding are covered under
[overnight margins and payments](#overnight-margins-and-payments).

### ForwardRateAgreement

<!-- generated:start ForwardRateAgreement -->
**Build.** `product()` reports `ForwardRateAgreement`. Conventions come from the trade template `EUR-EURIBOR-3M-FRA`.

```python
trade = hlx.templates.get("EUR-EURIBOR-3M-FRA").forward_rate_agreement(
    valuation, "3M", notional=25e6, struck_rate=0.0240, side="payer")
```

**Market needs.** `discount(EUR)`, `projection(EUR-EURIBOR-3M)`

**Market template.** `EUR-DUAL`

**Recipe.** `EUR` builds `discount(EUR)`, `projection(EUR-EURIBOR-3M)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** Read from [`fra`](../fpml.md#fra).

**Example.** `rates/fra`

**Notes.** One forward period on a term index, settled at the period start and discounted by the fixing itself:
N x tau x (F - K) / (1 + tau x F). The template sets the spot lag, period length and fixing lag. The
payer is the buyer and gains when the forward rises above the struck rate.

### RateFuture

<!-- generated:start RateFuture -->
**Build.** `product()` reports `RateFuture`. Conventions come from the trade template `USD-SOFR-3M-FUT`.

```python
trade = hlx.templates.get("USD-SOFR-3M-FUT").rate_future_contract(2027, 9, contracts=10.0, traded_price=96.30)
```

**Market needs.** `discount(USD)`, `projection(USD-SOFR)`

**Market template.** `USD-OIS`

**Recipe.** `USD` builds `discount(USD)`, `projection(USD-SOFR)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `rates/rate_futures`

**Notes.** A listed short-rate future held as a number of contracts at a traded price. Price is 100 less the rate.
The value is the move from the traded price and is not discounted, because the position is margined
daily. Without a model the futures rate equals the forward. Call `with_hull_white_convexity()` on the
contract and hold Hull-White parameters on the market for a convexity adjustment. Exchange trading
calendars are not modelled: the last trading day is computed on the index fixing calendar.

### ZeroCouponSwap

<!-- generated:start ZeroCouponSwap -->
**Build.** `product()` reports `ZeroCouponSwap`. Conventions come from the trade template `EUR-EURIBOR-3M-ZCS`.

```python
trade = hlx.templates.get("EUR-EURIBOR-3M-ZCS").zero_coupon_swap(
    valuation, "7Y", notional=25e6, fixed_rate=0.0265, side="payer")
```

**Market needs.** `discount(EUR)`, `projection(EUR-EURIBOR-3M)`

**Market template.** `EUR-DUAL`

**Recipe.** `EUR` builds `discount(EUR)`, `projection(EUR-EURIBOR-3M)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `rates/zero_coupon_swap`

**Notes.** One netted payment at maturity. The fixed side accrues one year fraction per whole year,
N x ((1 + K)^years - 1). The floating side compounds each period's fixing. Each floating period fixes
on the index lag, so a seasoned trade needs every fixing since its start.

### TenorBasisSwap

<!-- generated:start TenorBasisSwap -->
**Build.** `product()` reports `TenorBasisSwap`. Conventions come from the trade template `EUR-ESTR-EURIBOR-BASIS`.

```python
trade = hlx.templates.get("EUR-ESTR-EURIBOR-BASIS").tenor_basis_swap(
    dt.date(2026, 11, 4), dt.date(2031, 11, 4), notional=60e6, spread=0.0015)
```

**Market needs.** `discount(EUR)`, `projection(EUR-ESTR)`, `second_projection(EUR-EURIBOR-3M)`

**Market template.** `EUR-DUAL`

**Recipe.** `EUR` builds `discount(EUR)`, `projection(EUR-ESTR)`, `projection(EUR-EURIBOR-3M)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** Read from [`swap`](../fpml.md#swap).

**Example.** `rates/tenor_basis_swap`

**Notes.** Two floating legs in one currency on two indices of one template, over the same accrual dates. By
default the holder receives the first index plus the spread and pays the second flat. `spread_leg=`
moves the spread to the other index. Both projections must be on the market. `float_float_swap`
books as this product with independent schedules, gearings and notionals: see
[scheduled builders](#scheduled-swaps-and-exercise).

### CrossCurrencySwap

<!-- generated:start CrossCurrencySwap -->
**Build.** `product()` reports `CrossCurrencySwap`. Conventions come from the trade template `EUR-USD-ESTR-SOFR-BASIS`.

```python
trade = hlx.templates.get("EUR-USD-ESTR-SOFR-BASIS").cross_currency_swap(
    dt.date(2026, 11, 4), dt.date(2031, 11, 4), notional=40e6, fx_rate=1.1437, spread=-0.0014)
```

**Market needs.** `discount(USD)`, `projection(USD-SOFR)`, `foreign_discount(EUR-CSA-USD)`, `second_projection(EUR-ESTR)`

**Market template.** `USD-OIS + FX`

**Recipe.** `EUR` builds `projection(EUR-ESTR)`; `EUR-CSA-USD` builds `discount(EUR-CSA-USD)`; `USD` builds `discount(USD)`, `projection(USD-SOFR)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `FX_DELTA`
<!-- generated:end -->

**FpML.** Read from [`swap`](../fpml.md#swap).

**Example.** `rates/cross_currency_swap`, `collateral/cross_currency_csa`

**Notes.** Two legs in two currencies with notional exchange. The quoted leg carries the spread. Read
`market_data_needs()` for the valuation currency and the collateral-pair curve the trade declares. With a resetting leg, that leg's notional resets each
period at the forward FX rate and the change is paid. `with_resetting_leg(None)` on the template gives
constant notionals. The foreign leg discounts on its curve under the valuation currency's collateral,
so the market needs the collateral-pair curve such as `discount(EUR-CSA-USD)` and an FX spot.
Non-deliverable cross-currency swaps book as this product and settle in one currency.

### CmsSwap

<!-- generated:start CmsSwap -->
**Build.** `product()` reports `CmsSwap`. Conventions come from the trade template `EUR-EURIBOR-3M-IRS`.

```python
schedule = hlx.dates.schedule(dt.date(2026, 11, 4), dt.date(2031, 11, 4), "3M", hlx.Calendar("EUTA"), "ModFollowing")
fixed = hlx.legs.fixed_rate_leg(schedule, schedule.dates()[1:], "EUR", notional=20e6,
                                fixed_rate=0.0275, day_count="30E/360", direction="pay")
trade = hlx.products.cms_swap("EUR-EURIBOR-3M-IRS", "10Y", schedule, "ACT/360", notional=20e6,
                              other=fixed, spread=0.0, mean_reversion=0.01)
```

**Market needs.** `discount(EUR)`, `projection(EUR-EURIBOR-3M)`, `swaption_vol(EUR)`

**Market template.** `EUR-DUAL + RATE-VOLS`

**Recipe.** `EUR` builds `discount(EUR)`, `projection(EUR-EURIBOR-3M)`. Bound by the template outside a recipe: `swaption_vol(EUR)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `VEGA`, `VEGA_LADDER`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `rates/cms_swap`, `cashflows/cms_coupons`

**Notes.** A leg paying a swap index rate each period against another leg. A coupon pays the swap rate on its own
payment date, so its expected value is the forward swap rate plus a convexity adjustment. The
adjustment uses the linear terminal swap rate model off the swaption vol for the CMS tenor at the
stated mean reversion. The market needs swaption vols for the currency. A cap or floor on the CMS
rate is a term of the builder.

### CurvePin

<!-- generated:start CurvePin -->
**Build.** `product()` reports `CurvePin`. Built from stated terms: no trade template applies to this construction.

```python
trade = hlx.products.curve_pin("USD", dt.date(2036, 11, 2), "zero_rate")
```

**Market needs.** `discount(USD)`

**Market template.** `USD-OIS`

**Recipe.** `USD` builds `discount(USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `curves/curve_pin`

**Notes.** A curve's own reading at a date, as a zero rate or a discount factor. It is a calibration target for
pinning a node beyond the quoted instruments, built into a calibration instrument with `hlx.calibration.CalibrationInstrument.priced`.
It carries no cashflows and is not a trade to report P&L on.

## Rates options

### InterestRateCapFloor

<!-- generated:start InterestRateCapFloor -->
**Build.** `product()` reports `InterestRateCapFloor`. Built from stated terms: no trade template applies to this construction.

```python
trade = hlx.products.interest_rate_cap_floor(
    "USD-SOFR", dt.date(2026, 11, 4), dt.date(2031, 11, 4), notional=50e6, strike=0.0375, kind="cap", frequency="3M")
```

**Market needs.** `discount(USD)`, `projection(USD-SOFR)`, `cap_vol(USD)`

**Market template.** `USD-OIS + RATE-VOLS`

**Recipe.** `USD` builds `discount(USD)`, `projection(USD-SOFR)`. Bound by the template outside a recipe: `cap_vol(USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `VEGA`, `VEGA_LADDER`
<!-- generated:end -->

**FpML.** Read from [`capFloor`](../fpml.md#capfloor).

**Example.** `rates/cap_floor`, `rates/rate_vol_surface`

**Notes.** A strip of caplets or floorlets on one index. Each optionlet is priced with the Bachelier formula on
its forward off normal cap vols by option expiry. On a compounded overnight index a caplet is known
only when its period ends. On a term index it is known at the fixing before the period. The cap vol
surface holds no strike axis in the templates here: check strike and expiry coverage before reading a
vol sensitivity.

### EuropeanSwaption

<!-- generated:start EuropeanSwaption -->
**Build.** `product()` reports `EuropeanSwaption`. Conventions come from the trade template `USD-SOFR-OIS`.

```python
underlying = (hlx.templates.get("USD-SOFR-OIS").swap(valuation)
              .with_maturity("1Y5Y").with_notional(30e6).with_fixed_rate(0.0390).with_side("payer").build())
trade = hlx.products.european_swaption(underlying, dt.date(2027, 11, 2), strike=0.0390, side="payer")
```

**Market needs.** `discount(USD)`, `projection(USD-SOFR)`, `swaption_vol(USD)`

**Market template.** `USD-OIS + RATE-VOLS`

**Recipe.** `USD` builds `discount(USD)`, `projection(USD-SOFR)`. Bound by the template outside a recipe: `swaption_vol(USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `VEGA`, `VEGA_LADDER`
<!-- generated:end -->

**FpML.** Read from [`swaption`](../fpml.md#swaption).

**Example.** `rates/european_swaption`, `rates/rate_vol_surface`

**Notes.** The right to enter the underlying swap at expiry. The default engine reads normal vols on an expiry by
tenor grid and prices Bachelier on the forward swap rate times the forward annuity.
`engine="hull_white"` prices under the model the market holds instead. Settlement is physical unless
`settlement="cash"`, which uses the par-yield annuity. The underlying fixes the notional and dates. `implied_vol(market, premium)` inverts a premium.

### BermudanSwaption

<!-- generated:start BermudanSwaption -->
**Build.** `product()` reports `BermudanSwaption`. Conventions come from the trade template `USD-SOFR-OIS`.

```python
underlying = (hlx.templates.get("USD-SOFR-OIS").swap(valuation)
              .with_maturity("1Y5Y").with_notional(30e6).with_fixed_rate(0.0390).with_side("payer").build())
exercises = [dt.date(2027, 11, 2), dt.date(2028, 11, 2), dt.date(2029, 11, 1)]
trade = hlx.products.bermudan_swaption(underlying, exercises, strike=0.0390, side="payer")
```

**Market needs.** `discount(USD)`, `projection(USD-SOFR)`, `hull_white(USD)`

**Market template.** `USD-OIS + HULL-WHITE`

**Recipe.** `USD` builds `discount(USD)`, `projection(USD-SOFR)`. Bound by the template outside a recipe: `hull_white(USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `MARKET_VEGA`
<!-- generated:end -->

**FpML.** Read from [`swaption`](../fpml.md#swaption).

**Example.** `rates/bermudan_swaption`, `rates/scheduled_products`

**Notes.** The right to enter the remaining swap on any of several dates, priced on a one-factor Hull-White
trinomial lattice. The market must hold Hull-White parameters for the currency: there is no quoted
Bermudan vol to read. The swaption vol surface is not used by this product, so vega to it is absent.
Calibrate the model to co-terminal Europeans with `hlx.calibration.hull_white` when the price must
agree with the swaption market. `nonstandard_swaption` books as this product.

### CallableSwap

<!-- generated:start CallableSwap -->
**Build.** `product()` reports `CallableSwap`. Conventions come from the trade template `USD-SOFR-OIS`.

```python
swap = (hlx.templates.get("USD-SOFR-OIS").swap(valuation)
        .with_maturity("6Y").with_notional(40e6).with_fixed_rate(0.0385).with_side("payer").build())
trade = hlx.products.callable_swap(swap, [dt.date(2028, 11, 2), dt.date(2029, 11, 1)], callable_by="holder")
```

**Market needs.** `discount(USD)`, `projection(USD-SOFR)`, `hull_white(USD)`

**Market template.** `USD-OIS + HULL-WHITE`

**Recipe.** `USD` builds `discount(USD)`, `projection(USD-SOFR)`. Bound by the template outside a recipe: `hull_white(USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `MARKET_VEGA`
<!-- generated:end -->

**FpML.** Read from [`swap`](../fpml.md#swap).

**Example.** `rates/callable_swap`

**Notes.** A swap with a right to cancel on stated dates, held by `"holder"` or `"counterparty"`. It values as the
swap plus or minus the Bermudan right on the same Hull-White lattice, so it needs the same model
parameters. In FpML it is a swap carrying a cancelable provision. `scheduled_callable_swap` builds one
from a nonstandard swaption.

### FloatFloatSwaption

<!-- generated:start FloatFloatSwaption -->
**Build.** `product()` reports `FloatFloatSwaption`. Conventions come from the trade template `EUR-EURIBOR-6M-3M-SWAPTION`.

```python
trade = hlx.templates.get("EUR-EURIBOR-6M-3M-SWAPTION").float_float_swaption(
    dt.date(2027, 11, 2), dt.date(2027, 11, 4), dt.date(2032, 11, 4),
    notional=50e6, spread=-0.0008, normal_vol=0.0015, direction="receive")
```

**Market needs.** `discount(EUR)`, `projection(EUR-EURIBOR-6M)`, `second_projection(EUR-EURIBOR-3M)`

**Market template.** `EUR-DUAL`

**Recipe.** `EUR` builds `discount(EUR)`, `projection(EUR-EURIBOR-3M)`. Bound by the template outside a recipe: `projection(EUR-EURIBOR-6M)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `rates/float_float_swaption`

**Notes.** A European right to enter a two-index tenor basis swap. The holder receives the first index plus the
contractual spread and pays the second. Set `direction="pay"` to reverse the legs. The price is
the spread annuity times a Bachelier put on the fair basis for the receiver, or a call for the
opposite side. The normal volatility is one annual absolute number written on the trade in decimals,
not read from a surface on the market, so rebuild with a changed value for a vol scenario. Supply
both projection curves and the discount curve. With the stated builder, construct the underlying
tenor basis swap first. Exercise is European and physical only. Value is zero
from expiry: book an exercised swap separately.

## Overnight margins and payments

Set the conventions on an OIS template to reuse them in calibration helpers,
or on a single swap builder as in `rates/overnight_settlement`.

```python
terms = (hlx.templates.get("USD-SOFR-OIS")
         .with_spread(0.0037)
         .with_spread_compounding("daily")
         .with_rounding_precision(6))
swap = terms.swap("2028-02-08").with_maturity("18M").with_fixed_rate(0.034).build()
```

The low-level `hlx.legs.overnight_leg` and `overnight_coupon` functions accept
`spread`, `spread_compounding` and `rounding_precision`. The default `"simple"`
adds the margin after gearing. With `"daily"`, each bounded observation's
growth factor gains the spread times its accrual weight before multiplication.
Gearing applies to the resulting period rate. Arithmetic averaging requires
a simple spread.

Precision counts decimal places in the final decimal rate, from 0 through 16.
Halfway values round away from zero. A precision of 6 rounds 0.0345678 to
0.034568 before applying notional and accrual. Use `None` for full precision.
For unpaid coupons, `leg.overnight_rates(market)` shows the raw rate, the
spread contribution including gearing and the settlement rate.

`observation_cap` and `observation_floor` bound each daily rate. A projected
day is bounded at its forward rate, without the option value of the bound.
An observed fixing is bounded exactly. The coupon is therefore approximate
while a cap or floor is near the money. Price the daily caplets separately
for a book that depends on that value.

A payment grid can prevent an exact par spread. The solver chooses the
smaller absolute PV across the two sides of the crossing. Standard rate
sensitivities carry the unrounded rate derivative through settlement.
Use `swap.settlement_delta(down, up, step)` for the actual change in settled
PV divided by twice the market shock size.

FpML overnight streams accept nearest final-rate rounding. Straight
compounding on a single calculation period or daily periods selects daily
spread growth. SpreadExclusive adds the margin once. Grouped longer periods
with a nonzero straight spread are unsupported.

## Scheduled swaps and exercise

The paired `rates/scheduled_products` examples value eight contracts on one
synthetic EUR schedule. Start with a fixed versus IBOR template such as
`EUR-EURIBOR-3M-IRS`. The template checks the projection index. Supply
the actual coupon dates and payment lags through the legs. Each method also
exists in `hlx.products` with the template code as its first argument.

| Template method | Cashflows | Card |
|---|---|---|
| `cms_rate_bond(coupons, redemption=1.0)` | Received CMS strip and a final fraction of face | [StructuredNote](bonds.md#structurednote) |
| `amortising_cms_rate_bond(coupons)` | Each principal reduction on the preceding coupon's payment date, then the remaining face | [StructuredNote](bonds.md#structurednote) |
| `nonstandard_swap(fixed, floating)` | Independent rate, notional, gearing and spread schedules | [VanillaSwap](#vanillaswap) |
| `nonstandard_swaption(swap, exercise_dates)` | Right to enter the remaining scheduled payments | [BermudanSwaption](#bermudanswaption) |
| `periodic_cpi_swap(indexed, funding)` | Real coupons and principal scaled by CPI against IBOR and principal | [VanillaSwap](#vanillaswap) |
| `multiple_reset_swap(fixed, floating)` | Multiple resets inside each floating payment | [VanillaSwap](#vanillaswap) |

Use positive notionals and express direction with `Pay` or `Receive`. The
legs of a swap must have opposite directions, one currency and one discount
key. Use decimal rates. A vector specifies one value per period. Generic
bonds and CMS note settlement are on [the bonds page](bonds.md#generic-bonds).

### Two floating legs

Use `float_float_swap` on a tenor basis template. Supply opposite directions
in one currency with each strip on an index of that template. IBOR, overnight
and CMS coupons can have different payment schedules, gearings, spreads and
notionals. `intermediate_exchange` and `final_exchange` act on each leg.
The instrument uses the TenorBasisSwap representation. `float_float_report`
reports signed NPVs, signed BPS and fair spreads in input order. Each fair
spread is the first spread after shifting that entire leg in parallel.
The default estimate divides the residual by the signed annuity. Supply
`reprice=True` to solve the two break-even shifts numerically for nonlinear
coupons. A leg with no annuity reports NaN for its fair spread.

### Stepped swaps and exercise

For `nonstandard_swap`, the fixed and IBOR leg builders accept different
notional vectors. Supply fixed rate, floating gearing and floating spread
as scalars or vectors. `intermediate_exchange=True` pays each change in
principal on that leg's coupon date. `final_exchange=True` returns the last
balance. Both default to false.

A nonstandard swaption inherits the swap's side and coupon strikes. Give one
exercise date for European exercise or several increasing dates for Bermudan
exercise. Physical exercise enters the periods starting on or after the
exercise date. The first remaining accrual start must agree on both legs.
Optional signed cash `rebates` pay after `rebate_lag` business days on the
template calendar. The Hull-White tree prices each remaining coupon and
principal exchange. With separate curves or payment lags it freezes the
basis adjustment at the payment date to preserve each initial coupon PV.

`option.swaption_basket(market, method="naive")` returns unit co-terminal
ATM helpers. The `"delta_gamma"` method matches short-rate sensitivities
of the delivered swap at the exercise forward. It considers common coupon
ends, choosing the smallest absolute value residual among full-rank matches.
With only one independent stochastic payment it fits value and slope instead.
The basket uses the swaption surface for volatilities and market values.
A nonzero `value_residual` measures the remaining model value difference.

### Indexed and reset payments

For `periodic_cpi_swap`, use `hlx.legs.cpi_leg` with the registered index,
base level and observation lag. The final observation uses the last accrual
end. By default the indexed side pays growth on the inflation face and
the funding side pays its face less the inflation face. With
`growth_only=False` both sides pay full principal. Interest accrues on the
respective face throughout. The fair real rate and funding spread include
both principal flows.

For `multiple_reset_swap`, either supply `hlx.legs.multi_reset_leg` coupons
or group an explicit IBOR schedule with `leg.group_resets(3)`. Each group
pays on the last reset's payment date. A short final group is allowed.
Select `straight` to compound the spread with each reset, `spread_exclusive`
to add it once after compounding, `flat` to compound accrued amounts at
the geared index alone, or `averaged` for weighted averaging.
