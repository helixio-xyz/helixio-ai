# FX products

Each card follows [the card format](../products.md#how-to-read-a-card). The build blocks
on this page run in order after the setup block and need no market. To value a
trade, compose the named [market template](../market_templates.md) and call
`trade.npv(market)`. All terms and identifiers are illustrative.

## Pricing from terms

Use `fx/fx_forward` to verify the base currency, amount, terms currency,
spot date, value date and contractual outright. Supply a consistently
oriented spot and both curves under the stated collateral. Compare the
fair forward with the contract rate, then report discounted value in the
requested currency. Quote points need the mapping divisor. For NDFs specify
the fixing and settlement currencies. For options identify the delta and
premium conventions and the smile before translating delta to strike.

A pair is `(base, quote)` and a rate is units of quote per one base. A spot
is the price for delivery on the spot date, not today: `market.fx_settlement`
gives that date and `market.fx_rate_today` carries the spot back to today.

## Setup

```python
import datetime as dt
import helixio as hlx

valuation = dt.date(2026, 11, 2)
```

## Cards

### FxForward

<!-- generated:start FxForward -->
**Build.** `product()` reports `FxForward`. Built from stated terms: no trade template applies to this construction.

```python
trade = hlx.products.fx_forward("EUR", "USD", base_amount=25e6, contract_rate=1.1580, value_date=dt.date(2027, 5, 4))
```

**Market needs.** `discount(USD)`, `foreign_discount(EUR)`

**Market template.** `USD-OIS + FX`

**Recipe.** `EUR` builds `discount(EUR)`; `USD` builds `discount(USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `FX_DELTA`
<!-- generated:end -->

**FpML.** Read from [`fxSingleLeg`](../fpml.md#fxsingleleg) and [`strategy`](../fpml.md#strategy).

**Example.** `fx/fx_forward`, `fx/ndf`

**Notes.** An outright exchange on one value date. A positive `base_amount` buys the base currency. The fair
forward follows from covered interest parity: each leg discounts on its own currency's curve and the
trade values in the quote currency. Given `settlement_index`, `fixing_date` and `settlement_currency`
it is non-deliverable: it pays N x (1 - K / fixing) in the settlement currency and the local side
discounts on the curve under that collateral, marked from NDF outrights. An NDF template's `ndf`
verb sets the fixing and settlement terms from a tenor. A trade whose value date has passed is worth
nothing.

### FxSwap

<!-- generated:start FxSwap -->
**Build.** `product()` reports `FxSwap`. Built from stated terms: no trade template applies to this construction.

```python
near = hlx.products.fx_forward("EUR", "USD", base_amount=50e6, contract_rate=1.1437, value_date=dt.date(2026, 11, 4))
far = hlx.products.fx_forward("EUR", "USD", base_amount=-50e6, contract_rate=1.1690, value_date=dt.date(2027, 11, 4))
trade = hlx.products.fx_swap(near, far)
```

**Market needs.** `discount(USD)`, `foreign_discount(EUR)`

**Market template.** `USD-OIS + FX`

**Recipe.** `EUR` builds `discount(EUR)`; `USD` builds `discount(USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `FX_DELTA`
<!-- generated:end -->

**FpML.** Read from [`fxSwap`](../fpml.md#fxswap) and [`strategy`](../fpml.md#strategy).

**Example.** `fx/fx_swap`

**Notes.** A near and a far forward on one pair in opposite directions, booked as one trade. All the price is in
the swap points, the far outright less the near, which carry the interest differential over the
swap's life. The two forwards must share the pair. Value is the sum of the two legs in the quote
currency.

### FxExotic

<!-- generated:start FxExotic -->
**Build.** `product()` reports `FxExotic`. Built from stated terms: no trade template applies to this construction.

```python
trade = hlx.products.fx_geometric_asian("EUR", "USD", base_amount=20e6,
                                          kind="call", expiry=dt.date(2027, 5, 3), strike=1.16)
```

**Market needs.** `discount(USD)`, `foreign_discount(EUR)`, `fx_vol(EURUSD)`

**Market template.** `USD-OIS + FX`

**Recipe.** `EUR` builds `discount(EUR)`; `USD` builds `discount(USD)`. Bound by the template outside a recipe: `fx_vol(EURUSD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `FX_DELTA`, `FX_VEGA`, `FX_VEGA_LADDER`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `fx/fx_option`

**Notes.** All three European payoffs settle on expiry. The digital pays one quote unit
per unit of notional strictly in the money. The Asian averages geometrically
from valuation through expiry, with no historical fixings. Both use equivalent
flat carry and the strike volatility on the FX surface. The quanto also needs
a discount curve for the third currency. Supply fixed conversion and cross
volatility in settlement per quote, and correlation with quote per base.
These three inputs are contract assumptions. The drift adjustment is minus
correlation times both volatilities.

For discrete monitoring use `hlx.models.fx_path_risk(kind, spot, strike, times,
domestic, foreign, volatility, **terms)`. The last future observation is
expiry. Times are increasing year fractions, rates are continuous and all
volatilities are lognormal. The unit payoff settles at expiry.

| Kind | Additional terms |
|---|---|
| `arithmetic`, `geometric` | Equal weights for all future observations and optional realized `history`. |
| `lookback` | Fixed strike. Include spot, history and observed highs for a call or lows for a put. |
| `vanilla`, `digital` | Terminal payoff. A digital pays one strictly in the money. |
| `barrier` | `barrier=(level, upper, knock_in)`. Monitor at spot and at every observation, including touches. |
| `quanto`, `quanto_barrier` | `quanto=(conversion, cross_vol, settlement_rate)`, `correlation` and barrier terms where applicable. |
| `two_asset_barrier` | Apply barrier to `second=(spot, carry, volatility)`, simulated with the specified `correlation`. |

The simulation uses an even path count and reports standard errors across
independent antithetic pairs. Delta and gamma use common draws with relative
spot bumps (default 1%). Vega is the price change for +0.01 underlying
volatility. Sampling errors exclude bump and monitoring bias. Discontinuous
payoffs can have noisy Greeks. Historical fixings stay fixed on all bumps.

### FxOption

<!-- generated:start FxOption -->
**Build.** `product()` reports `FxOption`. Built from stated terms: no trade template applies to this construction.

```python
trade = hlx.products.fx_option("EUR", "USD", base_amount=20e6, kind="call",
                               expiry=dt.date(2027, 5, 3), value_date=dt.date(2027, 5, 5), strike=1.1600)
```

**Market needs.** `discount(USD)`, `foreign_discount(EUR)`, `fx_vol(EURUSD)`

**Market template.** `USD-OIS + FX`

**Recipe.** `EUR` builds `discount(EUR)`; `USD` builds `discount(USD)`. Bound by the template outside a recipe: `fx_vol(EURUSD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `FX_DELTA`, `FX_VEGA`, `FX_VEGA_LADDER`
<!-- generated:end -->

**FpML.** Read from [`fxOption`](../fpml.md#fxoption) and [`strategy`](../fpml.md#strategy).

**Example.** `fx/fx_option`, `fx/ndo`, `fx/fx_vol_surface`

**Notes.** A European vanilla priced by Garman-Kohlhagen on the forward to delivery, with the premium in the
quote currency. Strike it with `strike=` or by `delta=`, in which case the strike is solved off the
smile. A smile is quoted per expiry as ATM, 25-delta risk reversal and 25-delta butterfly. The delta
and premium conventions belong to the surface: check them before translating a delta to a strike.
Between expiries vols interpolate in total variance and beyond the wings they are flat. With a
settlement index it is non-deliverable and pays in the settlement currency. Exercise is European.

### Straddle

<!-- generated:start Straddle -->
**Build.** `product()` reports `Straddle`. Built from stated terms: no trade template applies to this construction.

```python
terms = dict(base_amount=30e6, expiry=dt.date(2027, 2, 2), value_date=dt.date(2027, 2, 4), strike=1.1500)
trade = hlx.products.straddle(hlx.products.fx_option("EUR", "USD", kind="call", **terms),
                              hlx.products.fx_option("EUR", "USD", kind="put", **terms))
```

**Market needs.** `discount(USD)`, `foreign_discount(EUR)`, `fx_vol(EURUSD)`

**Market template.** `USD-OIS + FX`

**Recipe.** `EUR` builds `discount(EUR)`; `USD` builds `discount(USD)`. Bound by the template outside a recipe: `fx_vol(EURUSD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `FX_DELTA`, `FX_VEGA`, `FX_VEGA_LADDER`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `fx/straddle_and_strangle`

**Notes.** Two options booked as one strategy: a call and a put for a straddle, or two wings for a strangle. The
legs are FX options on one pair or European swaptions. Legs on two pairs are refused. Value and risk
are the sum of the legs. A strategy quoted on one vol is rebuilt by pinning a flat surface at that
vol.
