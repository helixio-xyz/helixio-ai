# Credit products

Each card follows [the card format](../products.md#how-to-read-a-card). The build blocks
on this page run in order after the setup block and need no market. To value a
trade, compose the named [market template](../market_templates.md) and call
`trade.npv(market)`. All terms and identifiers are illustrative.

## Pricing from terms

Start with `credit/cds`. Specify the reference entity, seniority, currency,
protection side, coupon, effective date and maturity. Supply the discount
curve, recovery assumption and survival curve from consistent quotes.
Reconcile protection and premium legs before reporting NPV, par spread in
bp and CS01. Keep spread and upfront inputs distinct. An index needs the
correct series and version. A tranche needs attachment, detachment and
dependence inputs in addition to marginal default risk.

For the parallel shift of an index's base correlations, use
`hlx.credit.tranche_correlation_risk(tranche, market)` or Rust's
`tranche.parallel_correlation_risk(&market)`. Both return signed NPV
derivatives for a unit additive shift. Multiply delta by 0.01 and gamma
by 0.0001 for one correlation point. The second-order contribution to a
price change is half the scaled gamma. See `credit/cdo_tranche` for
the comparison with the sum of the bucketed adjoints.

A credit curve is keyed `ENTITY/SENIORITY/DOCCLAUSE/CCY`, so each tier of an
issuer is a curve of its own. A bare entity in a builder means senior
unsecured under the template's standard clause. An index curve is keyed
`FAMILY.SERIESvVERSION`. `with_credit_curve(key, survival, recovery=...)`
binds the curve and its recovery together.

## Setup

```python
import datetime as dt
import helixio as hlx

valuation = dt.date(2026, 11, 2)
```

## Single name and index

### CreditDefaultSwap

<!-- generated:start CreditDefaultSwap -->
**Build.** `product()` reports `CreditDefaultSwap`. Built from stated terms: no trade template applies to this construction.

```python
cds = hlx.products.credit_default_swap(valuation, "NORTHWIND", "USD", "5Y", notional=10e6, coupon=0.0100)
trade = cds
```

**Market needs.** `discount(USD)`, `credit_entity(NORTHWIND/SeniorUnSec/XR14/USD)`, `market_recovery(true)`

**Market template.** `USD-OIS + CREDIT`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `credit_entity(NORTHWIND/SeniorUnSec/XR14/USD)`, `market_recovery(true)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `CS01`, `CS01_BUCKETED`, `CS01_BY_CURVE`, `RECOVERY01`, `RECOVERY_BUMPED`, `RECOVERY_QUOTE_HELD`
<!-- generated:end -->

**FpML.** Read from [`creditDefaultSwap`](../fpml.md#creditdefaultswap).

**Example.** `credit/cds`, `calibration/credit_and_inflation`

**Notes.** A single-name CDS on the standard contract: a fixed coupon paid quarterly on the 20th of March, June,
September and December, Act/360, with maturity rolled to the next 20 June or 20 December. Give a
whole-year `tenor` (`"5Y"`) or a stated `maturity` for an off-cycle contract. `side` sets the
protection side. The gap between the coupon and the par spread is the upfront, settled three business days
after trade. Protection runs from the day after the trade. `fixed_recovery` overrides the market
recovery for this contract. `accrual_on_default` selects how the running coupon settles at a
default. There is no template method for a CDS, because the template carries no currency.

### ConfiguredCds

<!-- generated:start ConfiguredCds -->
**Build.** `product()` reports `ConfiguredCds`. Built from stated terms: no trade template applies to this construction.

```python
cds = hlx.products.credit_default_swap(valuation, "NORTHWIND", "USD", "5Y", notional=10e6, coupon=0.0100)

trade = hlx.Book().add("CDS-1", cds, 1.0, cds_config=hlx.credit.IsdaCdsConfig()).trades()[0].instrument
```

**Market needs.** `discount(USD)`, `credit_entity(NORTHWIND/SeniorUnSec/XR14/USD)`, `market_recovery(true)`

**Market template.** `USD-OIS + CREDIT`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `credit_entity(NORTHWIND/SeniorUnSec/XR14/USD)`, `market_recovery(true)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `CS01`, `CS01_BUCKETED`, `CS01_BY_CURVE`, `RECOVERY01`, `RECOVERY_BUMPED`, `RECOVERY_QUOTE_HELD`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `credit/cds`

**Notes.** A single-name CDS valued under stated numerical settings instead of the defaults. It is not built
directly: pass `cds_config=hlx.credit.IsdaCdsConfig(...)` to `book.add`, or to `npv`, `par_spread`
and the diagnostics of a CDS. The settings cover accrual bias, forwards within a coupon period, the
numerical fix near zero and whether settlement-date flows are included. Direct numerics can lose
precision near zero hazard. Only a single-name CDS accepts a configuration.

### IndexCreditDefaultSwap

<!-- generated:start IndexCreditDefaultSwap -->
**Build.** `product()` reports `IndexCreditDefaultSwap`. Built from stated terms: no trade template applies to this construction.

```python
series = hlx.credit.on_the_run("CDX.NA.IG", valuation)
trade = hlx.products.index_credit_default_swap("CDX.NA.IG", valuation, series, "5Y", notional=25e6)
```

**Market needs.** `discount(USD)`, `credit_entity(CDX.NA.IG.47v1)`, `market_recovery(true)`

**Market template.** `USD-OIS + CREDIT`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `credit_entity(CDX.NA.IG.47v1)`, `market_recovery(true)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `CS01`, `CS01_BUCKETED`, `CS01_BY_CURVE`, `RECOVERY01`, `RECOVERY_BUMPED`, `RECOVERY_QUOTE_HELD`
<!-- generated:end -->

**FpML.** Read from [`creditDefaultSwap`](../fpml.md#creditdefaultswap).

**Example.** `credit/index_cds`

**Notes.** An index CDS valued on the index's own curve, marked from the index quote and scaled by the index
factor. `hlx.credit.on_the_run(family, date)` gives the current series. A credit event removes a name
and re-versions the series, with the remaining notional scaled by the factor. Constituent reference
data and the index loss schedule are not modelled beyond the series roll dates: constituents and
weights for an intrinsic comparison are stated by hand.

### CreditDefaultSwapOption

<!-- generated:start CreditDefaultSwapOption -->
**Build.** `product()` reports `CreditDefaultSwapOption`. Built from stated terms: no trade template applies to this construction.

```python
expiry = dt.date(2027, 3, 22)
underlying = hlx.products.credit_default_swap(expiry, "NORTHWIND", "USD", "5Y", notional=20e6, coupon=0.0100)
trade = hlx.products.credit_default_swap_option(underlying, expiry, strike=0.0150, side="payer")
```

**Market needs.** `discount(USD)`, `credit_entity(NORTHWIND/SeniorUnSec/XR14/USD)`, `market_recovery(true)`, `credit_vol(NORTHWIND/SeniorUnSec/XR14/USD)`

**Market template.** `USD-OIS + CREDIT`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `credit_entity(NORTHWIND/SeniorUnSec/XR14/USD)`, `market_recovery(true)`, `credit_vol(NORTHWIND/SeniorUnSec/XR14/USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `CS01`, `CS01_BUCKETED`, `CS01_BY_CURVE`, `RECOVERY01`, `RECOVERY_BUMPED`, `RECOVERY_QUOTE_HELD`, `CREDIT_VEGA`, `CREDIT_VEGA_LADDER`
<!-- generated:end -->

**FpML.** Read from [`creditDefaultSwapOption`](../fpml.md#creditdefaultswapoption).

**Example.** `credit/cds_option`

**Notes.** A European option on a CDS, priced with Black's formula on the forward par spread with the forward
risky annuity as numeraire. A single-name option knocks out if the name defaults before expiry. A
front-end protection style settles that early default as the payer's protection. The credit vol is by
expiry per name with no strike dimension, so there is no smile. An index option is the Index style,
with its exercise price on the index's standard annuity.

## Baskets and tranches

### CdoTranche

<!-- generated:start CdoTranche -->
**Build.** `product()` reports `CdoTranche`. Built from stated terms: no trade template applies to this construction.

```python
series = hlx.credit.on_the_run("CDX.NA.IG", valuation)
trade = hlx.products.cdo_tranche("CDX.NA.IG", valuation, series, "5Y", pool_notional=50e6, attach=0.03, detach=0.07,
                                 coupon=0.0100)
```

**Market needs.** `discount(USD)`, `credit_entity(CDX.NA.IG.47v1)`, `market_recovery(true)`, `base_correlation(true)`

**Market template.** `USD-OIS + CREDIT`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `credit_entity(CDX.NA.IG.47v1)`, `market_recovery(true)`, `base_correlation(true)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `CS01`, `CS01_BUCKETED`, `CS01_BY_CURVE`, `RECOVERY01`, `RECOVERY_BUMPED`, `RECOVERY_QUOTE_HELD`, `CORRELATION`, `CORRELATION_BUMPED`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `credit/cdo_tranche`

**Notes.** A synthetic tranche of an index pool between an attachment and a detachment point, with the index's
maturity and premium dates. Defaults are correlated by a one-factor Gaussian copula in the large-pool
limit. Each tranche reads a base-correlation skew: the correlation for each detachment point that
reprices the tranche from zero to that point. The market needs the index curve, its recovery and the
skew under the same index key. A credit event erodes tranches from the bottom by the loss and from
the top by the recovery. The pool is read in the large-pool
limit, so name-level dispersion does not enter.

### NthToDefaultSwap

<!-- generated:start NthToDefaultSwap -->
**Build.** `product()` reports `NthToDefaultSwap`. Built from stated terms: no trade template applies to this construction.

```python
trade = hlx.products.nth_to_default_swap(valuation, ["ORIOLE", "PELICAN", "QUILLON"], 1, "USD", "5Y",
                                         notional=10e6, coupon=0.0300, correlation_key="BIRDS")
```

**Market needs.** `discount(USD)`, `market_recovery(true)`, `credit_basket(ORIOLE/SeniorUnSec/XR14/USD)`, `credit_basket(PELICAN/SeniorUnSec/XR14/USD)`, `credit_basket(QUILLON/SeniorUnSec/XR14/USD)`, `basket_correlation(BIRDS)`

**Market template.** `USD-OIS + CREDIT`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `market_recovery(true)`, `credit_basket(ORIOLE/SeniorUnSec/XR14/USD)`, `credit_basket(PELICAN/SeniorUnSec/XR14/USD)`, `credit_basket(QUILLON/SeniorUnSec/XR14/USD)`, `basket_correlation(BIRDS)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `CS01`, `CS01_BUCKETED`, `CS01_BY_CURVE`, `RECOVERY01`, `RECOVERY_BUMPED`, `RECOVERY_QUOTE_HELD`, `CORRELATION`, `CORRELATION_BUMPED`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `credit/nth_to_default`

**Notes.** Protection on the nth default in a basket of names, on the standard CDS calendar. Each name prices on
its own survival curve and recovery. Default times are joined by a one-factor copula, Gaussian or
double-t. The correlation is stated in the contract or read from the market under `correlation_key`.
Only a market correlation carries a risk row, because only it can move.

## Funded and linked

### CreditLinkedNote

<!-- generated:start CreditLinkedNote -->
**Build.** `product()` reports `CreditLinkedNote`. Built from stated terms: no trade template applies to this construction.

```python
trade = hlx.products.credit_linked_note(valuation, "NORTHWIND", "USD", "5Y", notional=10e6, coupon=0.0550)
```

**Market needs.** `discount(USD)`, `credit_entity(NORTHWIND/SeniorUnSec/XR14/USD)`, `market_recovery(true)`

**Market template.** `USD-OIS + CREDIT`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `credit_entity(NORTHWIND/SeniorUnSec/XR14/USD)`, `market_recovery(true)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `CS01`, `CS01_BUCKETED`, `CS01_BY_CURVE`, `RECOVERY01`, `RECOVERY_BUMPED`, `RECOVERY_QUOTE_HELD`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `credit/credit_linked_note`

**Notes.** A funded note on the standard CDS calendar. Its value has three parts: coupons, each paid only if the
name survives to its date; the redemption of the face on survival to maturity; and the recovery on
the face at a default before then. `fixed_recovery` fixes the recovery in the note's terms instead
of reading the market's.

### CreditLinkedSwap

<!-- generated:start CreditLinkedSwap -->
**Build.** `product()` reports `CreditLinkedSwap`. Built from stated terms: no trade template applies to this construction.

```python
schedule = hlx.dates.Schedule.from_dates([dt.date(2026, 12, 21)] + [dt.date(2026 + i, 12, 20) for i in range(1, 6)])
coupons = hlx.legs.fixed_rate_leg(schedule, schedule.dates()[1:], "USD", notional=10e6, fixed_rate=0.05,
                                  day_count="30/360", direction="receive")
trade = hlx.products.credit_linked_swap("NORTHWIND/SeniorUnSec/XR14/USD", "USD", [(coupons, "contingent")])
```

**Market needs.** `discount(USD)`, `credit_entity(NORTHWIND/SeniorUnSec/XR14/USD)`, `market_recovery(true)`

**Market template.** `USD-OIS + CREDIT`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `credit_entity(NORTHWIND/SeniorUnSec/XR14/USD)`, `market_recovery(true)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `CS01`, `CS01_BUCKETED`, `CS01_BY_CURVE`, `RECOVERY01`, `RECOVERY_BUMPED`, `RECOVERY_QUOTE_HELD`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `credit/credit_linked_swap`

**Notes.** Legs tagged with a role against one reference entity: `"independent"` discounts as an ordinary leg,
`"contingent"` weights each payment by survival to its date, `"default"` pays each amount on a
default in its period times the loss given default and `"recovery"` pays it times the recovery. The
accrued coupon at a default settles by a stated rule. A default payment is made at the default, at
the period end or at maturity as stated. Recovery is the market's unless the contract fixes it. Legs
may be in several currencies.

### CreditLinkedMoneyMarket

<!-- generated:start CreditLinkedMoneyMarket -->
**Build.** `product()` reports `CreditLinkedMoneyMarket`. Built from stated terms: no trade template applies to this construction.

```python
schedule = hlx.dates.Schedule.from_dates([dt.date(2026 + i, 11, 4) for i in range(6)])
loan = hlx.products.money_market(schedule, "USD", kind="loan", direction="lend", notional=25e6, rate=0.0525,
                                 day_count="ACT/360")

trade = hlx.products.credit_linked_money_market(loan, "NORTHWIND/SeniorUnSec/XR14/USD")
```

**Market needs.** `discount(USD)`, `credit_entity(NORTHWIND/SeniorUnSec/XR14/USD)`, `market_recovery(true)`

**Market template.** `USD-OIS + CREDIT`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `credit_entity(NORTHWIND/SeniorUnSec/XR14/USD)`, `market_recovery(true)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `CS01`, `CS01_BUCKETED`, `CS01_BY_CURVE`, `RECOVERY01`, `RECOVERY_BUMPED`, `RECOVERY_QUOTE_HELD`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `financing/loan`

**Notes.** A deposit or loan valued on a borrower's credit. The servicing is weighted by the borrower's survival,
with recovery on the principal outstanding at a default. A drawdown paid today is not weighted. Build
the loan first with `money_market` and tag it with the credit key.

## Single-name CDS risk

Use `hlx.credit.cds_option_implied_vol(underlying, expiry, strike=k, premium=p, side="payer", market=m)`
for a long knockout option. Enter a decimal spread and a positive premium in
contract currency, using zero for a worthless option at intrinsic. Both the payer
and receiver use the forward CDS risky annuity. The protection start must follow
expiry. The supported annual volatility range runs from zero through 5.

Use `hlx.credit.cds_jump_to_default(spot, m)` for the signed change from today's
mark to immediate protection settlement. A buyer receives the face amount times
one minus recovery and a seller pays it. The scenario cancels other outstanding
cash flows and excludes further accrual and delay. Use a live single-name CDS
covering tomorrow. A fixed contractual recovery takes precedence over market
recovery. See the paired `credit/cds_option` examples.
