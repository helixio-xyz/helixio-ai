# Inflation products

Each card follows [the card format](../products.md#how-to-read-a-card). The build blocks
on this page run in order after the setup block and need no market. To value a
trade, compose the named [market template](../market_templates.md) and call
`trade.npv(market)`. All terms and identifiers are illustrative.

## Pricing from terms

In `inflation/zero_coupon_inflation_swap`, confirm index, lag, interpolation,
base level, maturity, direction and fixed annual rate. Add published fixings
through the synthetic close and calibrate remaining levels from quoted
maturities. Discount the terminal difference and report the fair annual
rate and currency NPV. Missing published index levels require investigation.
Year-on-year payoffs have a separate reset schedule and options need volatility.

Published index levels are fixings: `(index, first of the month measured,
level)`. Months after the last print come from an inflation curve, built from
forward levels with `hlx.curves.InflationCurve` or solved from breakevens with
`hlx.calibration.inflation`. The inflation-linked bond is on
[the bonds page](bonds.md#inflationlinkedbond) and CPI-linked swap legs are
under [scheduled builders](rates.md#indexed-and-reset-payments).

## Setup

```python
import datetime as dt
import helixio as hlx

valuation = dt.date(2026, 11, 2)
```

## Cards

### ZeroCouponInflationSwap

<!-- generated:start ZeroCouponInflationSwap -->
**Build.** `product()` reports `ZeroCouponInflationSwap`. Built from stated terms: no trade template applies to this construction.

```python
trade = hlx.products.zero_coupon_inflation_swap("USD", "US-CPI-U", valuation, dt.date(2031, 11, 2),
                                                notional=25e6, fixed_rate=0.0245)
```

**Market needs.** `discount(USD)`, `inflation(US-CPI-U)`

**Market template.** `USD-OIS + INFLATION`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `inflation(US-CPI-U)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** Read from [`swap`](../fpml.md#swap).

**Example.** `inflation/zero_coupon_inflation_swap`, `curves/inflation_curves`

**Notes.** One payment each side at maturity. The indexed side pays the index ratio less one and the fixed side
accrues (1 + K)^tau - 1 on ACT/365F. Both index dates are observed with the index lag, the reference
level for a day interpolated between the two monthly prints around it. Both amounts discount on the
currency's curve. `par_rate(market)` is the breakeven. In FpML it is a swap with an inflation
stream.

### YoyInflationSwap

<!-- generated:start YoyInflationSwap -->
**Build.** `product()` reports `YoyInflationSwap`. Built from stated terms: no trade template applies to this construction.

```python
trade = hlx.products.yoy_inflation_swap("USD", "US-CPI-U", dt.date(2026, 11, 4), dt.date(2031, 11, 4),
                                        notional=25e6, fixed_rate=0.0245)
```

**Market needs.** `discount(USD)`, `inflation(US-CPI-U)`

**Market template.** `USD-OIS + INFLATION`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `inflation(US-CPI-U)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** Read from [`swap`](../fpml.md#swap).

**Example.** `inflation/yoy_inflation_swap`

**Notes.** Annual index ratios against fixed coupons. Periods run annually from the start date and each pays on
its own end date. The indexed coupon is the year's growth on the same year fraction as the fixed
coupon. The swap does not write cashflow records:
`cashflow_records` refuses it.

### ZeroCouponInflationCapFloor

<!-- generated:start ZeroCouponInflationCapFloor -->
**Build.** `product()` reports `ZeroCouponInflationCapFloor`. Built from stated terms: no trade template applies to this construction.

```python
trade = hlx.products.zero_coupon_inflation_cap_floor("USD", "US-CPI-U", dt.date(2026, 11, 4), dt.date(2031, 11, 4),
                                                     notional=25e6, strike=0.0250, kind="cap")
```

**Market needs.** `discount(USD)`, `cpi_inflation_vol(US-CPI-U)`, `inflation(US-CPI-U)`

**Market template.** `USD-OIS + INFLATION`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `cpi_inflation_vol(US-CPI-U)`, `inflation(US-CPI-U)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `INFLATION_VEGA`, `INFLATION_VEGA_LADDER`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `inflation/inflation_caps_and_floors`

**Notes.** An option on cumulative inflation to maturity, paying N x max(w (I(T) / I(T0) - (1 + K)^tau), 0).
Valued under the normal model off a zero-coupon vol surface by maturity and strike, bound with
`with_cpi_vols`. Check strike and maturity coverage of the surface before reading a vol
sensitivity.

### YoyInflationCapFloor

<!-- generated:start YoyInflationCapFloor -->
**Build.** `product()` reports `YoyInflationCapFloor`. Built from stated terms: no trade template applies to this construction.

```python
trade = hlx.products.yoy_inflation_cap_floor("USD", "US-CPI-U", dt.date(2026, 11, 4), dt.date(2031, 11, 4),
                                             notional=25e6, strike=0.0250, kind="cap")
```

**Market needs.** `discount(USD)`, `yoy_inflation_vol(US-CPI-U)`, `inflation(US-CPI-U)`

**Market template.** `USD-OIS + INFLATION`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `yoy_inflation_vol(US-CPI-U)`, `inflation(US-CPI-U)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `INFLATION_VEGA`, `INFLATION_VEGA_LADDER`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `inflation/inflation_caps_and_floors`

**Notes.** A strip of options on annual inflation, each optionlet paying N x tau x max(w (growth - K), 0) for
its year. Valued under the normal model off a year-on-year vol surface bound with `with_yoy_vols`,
each optionlet at its own expiry. The year-on-year and zero-coupon surfaces are separate inputs and
are not derived from one another.
