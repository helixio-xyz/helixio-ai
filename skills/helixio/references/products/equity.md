# Equity products

Each card follows [the card format](../products.md#how-to-read-a-card). The build blocks
on this page run in order after the setup block and need no market. To value a
trade, compose the named [market template](../market_templates.md) and call
`trade.npv(market)`. All terms and identifiers are illustrative.

## Pricing from terms

Use `equity/equity_option` for ticker, spot, dividend assumptions, expiry,
strike and call or put. Match the rate curve and volatility surface to the
currency and quote date. Report whether value and delta are per unit or for
the entire position. Check strike and expiry coverage before interpreting
a volatility sensitivity. Barrier terms and baskets require their own
monitoring and weighting conventions. Use `equity/equity_total_return_swap`
for financing legs and dividend treatment.

For a European single barrier, `dividend_yield` is a continuous decimal yield
or a constant foreign rate. `dividends` holds dated cash amounts per share.
With future cash payments the pricer uses a finite-difference grid, a flat
rate from the expiry discount factor and volatility at the option strike.
The `grid` setting defaults to 200 intervals. Refine it to check convergence.
Without cash payments the barrier uses the analytical formula.

`implied_vol(market, premium, min_vol=..., max_vol=...)` takes the signed
premium for the full quantity. A barrier price may have two roots. Choose
a bracket around the desired root. Same-sign endpoint residuals raise an
error even when there are two roots inside. Expired options and spots at
or through the barrier cannot be inverted.

## Setup

```python
import datetime as dt
import helixio as hlx

valuation = dt.date(2026, 11, 2)
```

## Cards

### EquityOption

<!-- generated:start EquityOption -->
**Build.** `product()` reports `EquityOption`. Built from stated terms: no trade template applies to this construction.

```python
trade = hlx.products.equity_option("NWND", "USD", strike=90.0, expiry=dt.date(2027, 11, 19), kind="call", quantity=10_000.0)
```

**Market needs.** `discount(USD)`, `equity_spot(NWND)`, `equity_vol(NWND)`

**Market template.** `USD-OIS + EQUITY`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `equity_spot(NWND)`, `equity_vol(NWND)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `EQUITY_DELTA`, `EQUITY_VEGA`
<!-- generated:end -->

**FpML.** Read from [`equityOption`](../fpml.md#equityoption).

**Example.** `equity/equity_option`

**Notes.** A European, American or European barrier option on a share. The quantity is the number of shares and
a negative quantity is short. The vol surface is lognormal by expiry and strike, read sticky-strike:
linear in vol across strikes, linear in total variance across expiries and flat beyond the grid. The
European premium is Black-Scholes on the forward and the American one is Barone-Adesi-Whaley. Vanilla
options price on the dividend-free forward, so for a dividend payer the forward, parity and early
exercise are overstated. Barrier options are European only. `expiry` is a date. For a cash-settled
option that expires at an instant, see [listed options](../intraday.md).

### BasketOption

<!-- generated:start BasketOption -->
**Build.** `product()` reports `BasketOption`. Built from stated terms: no trade template applies to this construction.

```python
assets = [dict(name="NWND", currency="USD", weight=1.0, volatility=0.28, yield_rate=0.0),
          dict(name="HLCN", currency="USD", weight=0.4, volatility=0.22, yield_rate=0.0)]
trade = hlx.products.basket_option(assets, "USD", expiry=dt.date(2027, 11, 19), kind="call", strike=90.0,
                                   payoff="best_of", correlations=[[1.0, 0.4], [0.4, 1.0]])
```

**Market needs.** `discount(USD)`, `equity_spot(NWND)`, `equity_spot(HLCN)`

**Market template.** `USD-OIS + EQUITY`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `equity_spot(NWND)`, `equity_spot(HLCN)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `EQUITY_DELTA`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `equity/basket_option`

**Notes.** One European option on several shares or FX rates quoted in the payout currency. `payoff` is
`basket`, `best_of`, `worst_of`, `spread`, `exchange` or `correlation`, and `correlation` needs a `trigger`.
Ask for each name's weight, volatility and yield and for the correlation matrix: they are fixed in the
trade, so the market's vol surface is not read and the book reports no vega. Weights are units. All prices
fix together at expiry, with no quanto adjustment. General baskets, extrema and spreads are priced by
fixed-seed simulation, so state the sampling error. Exchange and correlation payoffs use formulas.

### EquityTotalReturnSwap

<!-- generated:start EquityTotalReturnSwap -->
**Build.** `product()` reports `EquityTotalReturnSwap`. Built from stated terms: no trade template applies to this construction.

```python
resets = [dt.date(2026, 11, 4), dt.date(2027, 2, 4), dt.date(2027, 5, 4), dt.date(2027, 8, 4)]
trade = hlx.products.equity_total_return_swap("NWND", "USD", quantity=10_000.0, initial_price=84.50,
                                              reset_schedule=resets, funding_rate=0.0410)
```

**Market needs.** `discount(USD)`, `equity_spot(NWND)`

**Market template.** `USD-OIS + EQUITY`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `equity_spot(NWND)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `EQUITY_DELTA`
<!-- generated:end -->

**FpML.** Read from [`returnSwap`](../fpml.md#returnswap).

**Example.** `equity/equity_total_return_swap`

**Notes.** The share's total return against funding, resetting periodically: at each reset the price return and
the dividends gone ex in the period settle and the notional resets to the new price. Funding is a
fixed rate or an overnight index plus a margin, accrued on the notional at the period's start price.
Between resets the swap is worth the period under way. Dividends are fixings under `DIV-<ticker>` on
their ex-dates, and a period that has started needs the index fixings it has accrued.
`equity_basket_total_return_swap` takes `{"equity": ..., "quantity": ..., "initial_price": ...}` per share and books as
this product. No equity vol is read.
