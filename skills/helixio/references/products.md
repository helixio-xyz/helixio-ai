# Products

There are three ways to build a trade. Prefer them in this order.

1. **A template**, when the trade is a standard market contract. The template
   supplies the calendar, frequencies, day counts and lags.
2. **A product builder** in `hlx.products`, when the terms are stated.
3. **FpML**, when the trade arrives as a confirmation. See [FpML](fpml.md).

Every bookable product has one card. A card says how to build the product,
what it needs from a market, which [market template](market_templates.md)
supplies that, whether a confirmation can be read into it, and what the
valuation assumes. Run `help(hlx.products.<name>)` before a first use: a
card's build block shows one construction and the docstring states every
default.

## Product cards

| Family | Cards |
|---|---|
| [Rates](products/rates.md) | [VanillaSwap](products/rates.md#vanillaswap), [OvernightIndexedSwap](products/rates.md#overnightindexedswap), [ForwardRateAgreement](products/rates.md#forwardrateagreement), [RateFuture](products/rates.md#ratefuture), [ZeroCouponSwap](products/rates.md#zerocouponswap), [TenorBasisSwap](products/rates.md#tenorbasisswap), [CrossCurrencySwap](products/rates.md#crosscurrencyswap), [CmsSwap](products/rates.md#cmsswap), [InterestRateCapFloor](products/rates.md#interestratecapfloor), [EuropeanSwaption](products/rates.md#europeanswaption), [BermudanSwaption](products/rates.md#bermudanswaption), [CallableSwap](products/rates.md#callableswap), [FloatFloatSwaption](products/rates.md#floatfloatswaption), [CurvePin](products/rates.md#curvepin) |
| [FX](products/fx.md) | [FxForward](products/fx.md#fxforward), [FxSwap](products/fx.md#fxswap), [FxOption](products/fx.md#fxoption), [FxExotic](products/fx.md#fxexotic), [Straddle](products/fx.md#straddle) |
| [Bonds](products/bonds.md) | [CallableBond](products/bonds.md#callablebond), [ZeroCouponBond](products/bonds.md#zerocouponbond), [FloatingRateNote](products/bonds.md#floatingratenote), [InflationLinkedBond](products/bonds.md#inflationlinkedbond), [PaymentInKindBond](products/bonds.md#paymentinkindbond), [StructuredNote](products/bonds.md#structurednote), [AssetSwap](products/bonds.md#assetswap), [CrossCurrencyAssetSwap](products/bonds.md#crosscurrencyassetswap), [RepackNote](products/bonds.md#repacknote), [BondOption](products/bonds.md#bondoption), [BondFuturePosition](products/bonds.md#bondfutureposition), [BondFutureOption](products/bonds.md#bondfutureoption), [MortgagePool](products/bonds.md#mortgagepool), [ConvertibleBond](products/bonds.md#convertiblebond), [LatticeConvertible](products/bonds.md#latticeconvertible), [CatastropheBond](products/bonds.md#catastrophebond) |
| [Financing and cash](products/financing.md) | [BondForward](products/financing.md#bondforward), [BondTotalReturnSwap](products/financing.md#bondtotalreturnswap), [Repo](products/financing.md#repo), [OpenRepo](products/financing.md#openrepo), [SecuritiesLoan](products/financing.md#securitiesloan), [TriPartyRepo](products/financing.md#tripartyrepo), [MoneyMarket](products/financing.md#moneymarket), [CallableMoneyMarket](products/financing.md#callablemoneymarket), [Fee](products/financing.md#fee) |
| [Credit](products/credit.md) | [CreditDefaultSwap](products/credit.md#creditdefaultswap), [ConfiguredCds](products/credit.md#configuredcds), [IndexCreditDefaultSwap](products/credit.md#indexcreditdefaultswap), [CreditDefaultSwapOption](products/credit.md#creditdefaultswapoption), [CdoTranche](products/credit.md#cdotranche), [NthToDefaultSwap](products/credit.md#nthtodefaultswap), [CreditLinkedNote](products/credit.md#creditlinkednote), [CreditLinkedSwap](products/credit.md#creditlinkedswap), [CreditLinkedMoneyMarket](products/credit.md#creditlinkedmoneymarket) |
| [Inflation](products/inflation.md) | [ZeroCouponInflationSwap](products/inflation.md#zerocouponinflationswap), [YoyInflationSwap](products/inflation.md#yoyinflationswap), [ZeroCouponInflationCapFloor](products/inflation.md#zerocouponinflationcapfloor), [YoyInflationCapFloor](products/inflation.md#yoyinflationcapfloor) |
| [Equity](products/equity.md) | [EquityOption](products/equity.md#equityoption), [EquityTotalReturnSwap](products/equity.md#equitytotalreturnswap) |

## Pricing from terms

Each family page opens with what to establish before pricing in that asset
class. For a new request first establish the as-of date, source, direction,
unit of size, settlement terms, collateral and reporting currency. Inspect
`instrument.market_data_needs()` and `instrument.fixings_needed(date)` before
valuation. Report assumptions and gaps with the result. Run the example a
card names from the matching checkout as described in
[the example index](examples.md). Each uses a synthetic market for
reproducibility.

## How to read a card

A card is a heading named for the product, followed by eight labelled parts
in this order.

| Part | What it holds |
|---|---|
| **Build.** | The name `product()` reports and one runnable construction on illustrative terms. |
| **Market needs.** | What `market_data_needs()` declares for that construction, as `kind(key)`. Your trade's keys follow its own currency, index and names. |
| **Market template.** | The base and layers in [market templates](market_templates.md) that value the construction. |
| **Recipe.** | The recipe keys whose quotes build the declared curves, then the inputs bound outside a recipe. |
| **Measures.** | The risk presets a book holding the construction can answer on that market. |
| **FpML.** | The confirmation element read into the product, or that there is no FpML route. |
| **Example.** | Worked examples under `examples/python/` in a checkout. |
| **Notes.** | Conventions, modelling assumptions and what the valuation does not cover. |

The first five parts are generated from the installed library, so they state
what it does. Size, side and dates on a card are placeholders: replace them
with the confirmed terms.

## Templates

`hlx.templates.catalogue()` lists every template with its `code`, `family` and
`group`. `hlx.templates.get(code)` returns one. Families include OIS, IRS,
meeting-date OIS, FRA, rate future, deposit, tenor basis swap, zero-coupon
swap, cross-currency swap, FX swap, NDF, NDO, NDS, CDS, swaption, bond, bond
future option, repo and total return swap.

A swap template drafts a trade and a draft is finished by `build()` or
`at_par(market)`:

```python
import datetime as dt
import helixio as hlx

valuation = dt.date(2026, 11, 2)
sheet = {"USD-SOFR-OIS": {"1Y": 0.0372, "2Y": 0.0362, "3Y": 0.0361,
                          "5Y": 0.0368, "10Y": 0.0389, "30Y": 0.0405}}
market = hlx.MarketContext(valuation).with_recipe_quotes("USD", sheet)
sofr = hlx.templates.get("USD-SOFR-OIS")

stated = (sofr.swap(valuation)            # trade date; spot follows from the template
          .with_maturity("5Y")            # a tenor, a forward tenor ("2Y2Y") or a date
          .with_notional(40e6)
          .with_fixed_rate(0.0375)
          .with_side("payer")             # default is the receiver
          .build())
struck = sofr.swap(valuation).with_maturity("2Y2Y").with_notional(75e6).at_par(market)
short_form = sofr.vanilla_swap(valuation, "5Y", fixed_rate=0.0375, notional=40e6, side=hlx.products.Side.Receiver)

stated.contract_dates()                   # [('effective', date), ('termination', date)]
sofr.conventions()                        # what the template sets
```

Other template verbs, each on the templates of its family: `vanilla_swap`,
`zero_coupon_swap`, `tenor_basis_swap`, `cross_currency_swap`,
`forward_rate_agreement`, `rate_future`, `money_market`, `ndf`, `ndo`, `nds`,
`repo`, `securities_loan`, `tri_party_repo`. The `with_*` methods on a template
return a template with one convention changed.

Template verbs by card:

| Template verb | Card |
|---|---|
| `swap`, `vanilla_swap` | [VanillaSwap](products/rates.md#vanillaswap), [OvernightIndexedSwap](products/rates.md#overnightindexedswap) |
| `zero_coupon_swap` | [ZeroCouponSwap](products/rates.md#zerocouponswap) |
| `tenor_basis_swap` | [TenorBasisSwap](products/rates.md#tenorbasisswap) |
| `cross_currency_swap` | [CrossCurrencySwap](products/rates.md#crosscurrencyswap) |
| `forward_rate_agreement` | [ForwardRateAgreement](products/rates.md#forwardrateagreement) |
| `rate_future`, `rate_future_contract` | [RateFuture](products/rates.md#ratefuture) |
| `money_market` | [MoneyMarket](products/financing.md#moneymarket) |
| `ndf` | [FxForward](products/fx.md#fxforward) |
| `ndo` | [FxOption](products/fx.md#fxoption) |
| `nds` | [VanillaSwap](products/rates.md#vanillaswap), [CrossCurrencySwap](products/rates.md#crosscurrencyswap) |
| `repo` | [Repo](products/financing.md#repo), [OpenRepo](products/financing.md#openrepo) |
| `securities_loan` | [SecuritiesLoan](products/financing.md#securitiesloan) |
| `tri_party_repo` | [TriPartyRepo](products/financing.md#tripartyrepo) |
| `float_float_swaption` | [FloatFloatSwaption](products/rates.md#floatfloatswaption) |
| `convertible_bond` | [ConvertibleBond](products/bonds.md#convertiblebond) |
| `catastrophe_bond` | [CatastropheBond](products/bonds.md#catastrophebond) |

## Sizing by DV01

A desk sizes a rate trade by its risk: "10k" is 10,000 of DV01 per basis
point. `book.add(id, instrument, dv01=...)` solves the quantity on the book's
market so the position's DV01 is the target in magnitude. A positive target
holds the instrument as built, a negative one short; a swap's side is never
changed by sizing, and a bond booked from an identifier sizes the same way.
Give `quantity` or `dv01`, not both; the book must carry a market.

```python
fwd = sofr.swap(valuation).with_maturity("5Y5Y").at_par(market)
book = hlx.Book(market=market).add("REC-5Y5Y", fwd, dv01=10_000)
sized = book.trades()[0].quantity          # the quantity solved for 10k
```

`hlx.products.vanilla_swap` takes dates only, where the template form takes a
tenor:

```python
dated = hlx.products.vanilla_swap(
    "USD", dt.date(2026, 11, 4), dt.date(2031, 11, 4),
    fixed_rate=0.0375, index="USD-SOFR", notional=40e6, side="payer",
)
```

## Builders

Every name below is `hlx.products.<name>`. The example column is the file
under `examples/python/` in a checkout.

| Builder | Card | Example |
|---|---|---|
| `vanilla_swap` | [VanillaSwap](products/rates.md#vanillaswap), [OvernightIndexedSwap](products/rates.md#overnightindexedswap) | `rates/interest_rate_swap` |
| `swap_from_legs` | [VanillaSwap](products/rates.md#vanillaswap) | `cashflows/legs_and_coupons` |
| `meeting_ois` | [OvernightIndexedSwap](products/rates.md#overnightindexedswap) | `curves/recipe_helpers` |
| `cms_swap` | [CmsSwap](products/rates.md#cmsswap) | `rates/cms_swap` |
| `generic_bond` | [StructuredNote](products/bonds.md#structurednote) | `rates/scheduled_products` |
| `float_float_swap` | [TenorBasisSwap](products/rates.md#tenorbasisswap) | `rates/scheduled_products` |
| `cms_rate_bond`, `amortising_cms_rate_bond` | [StructuredNote](products/bonds.md#structurednote) | `rates/scheduled_products` |
| `nonstandard_swap`, `periodic_cpi_swap`, `multiple_reset_swap` | [VanillaSwap](products/rates.md#vanillaswap) | `rates/scheduled_products` |
| `nonstandard_swaption` | [BermudanSwaption](products/rates.md#bermudanswaption) | `rates/scheduled_products` |
| `scheduled_callable_swap` | [CallableSwap](products/rates.md#callableswap) | `rates/scheduled_products` |
| `float_float_swaption_on` | [FloatFloatSwaption](products/rates.md#floatfloatswaption) | `rates/float_float_swaption` |
| `european_swaption` | [EuropeanSwaption](products/rates.md#europeanswaption) | `rates/european_swaption` |
| `bermudan_swaption` | [BermudanSwaption](products/rates.md#bermudanswaption) | `rates/bermudan_swaption` |
| `callable_swap` | [CallableSwap](products/rates.md#callableswap) | `rates/callable_swap` |
| `interest_rate_cap_floor` | [InterestRateCapFloor](products/rates.md#interestratecapfloor) | `rates/cap_floor` |
| `curve_pin` | [CurvePin](products/rates.md#curvepin) | `curves/curve_pin` |
| `fx_forward` | [FxForward](products/fx.md#fxforward) | `fx/fx_forward` |
| `fx_swap` | [FxSwap](products/fx.md#fxswap) | `fx/fx_swap` |
| `fx_option` | [FxOption](products/fx.md#fxoption) | `fx/fx_option` |
| `fx_digital`, `fx_geometric_asian`, `fx_quanto` | [FxExotic](products/fx.md#fxexotic) | `fx/fx_option` |
| `straddle` | [Straddle](products/fx.md#straddle) | `fx/straddle_and_strangle` |
| `fixed_rate_bond`, `callable_bond` | [CallableBond](products/bonds.md#callablebond) | `bonds/fixed_rate_bond` |
| `zero_coupon_bond` | [ZeroCouponBond](products/bonds.md#zerocouponbond) | `bonds/zero_coupon_bond` |
| `floating_rate_note` | [FloatingRateNote](products/bonds.md#floatingratenote) | `bonds/floating_rate_note` |
| `inflation_linked_bond` | [InflationLinkedBond](products/bonds.md#inflationlinkedbond) | `bonds/inflation_linked_bond` |
| `payment_in_kind_bond` | [PaymentInKindBond](products/bonds.md#paymentinkindbond) | `bonds/pik_bond` |
| `structured_note` | [StructuredNote](products/bonds.md#structurednote) | `bonds/structured_note` |
| `mortgage_pool`, `mortgage_scenario` | [MortgagePool](products/bonds.md#mortgagepool) | `bonds/mortgage_pool` |
| `convertible_bond` | [ConvertibleBond](products/bonds.md#convertiblebond) | `bonds/convertible_bond` |
| `lattice_convertible` | [LatticeConvertible](products/bonds.md#latticeconvertible) | `bonds/convertible_bond` |
| `catastrophe_bond` | [CatastropheBond](products/bonds.md#catastrophebond) | `bonds/catastrophe_bond` |
| `asset_swap` | [AssetSwap](products/bonds.md#assetswap), [CrossCurrencyAssetSwap](products/bonds.md#crosscurrencyassetswap) | `bonds/asset_swap` |
| `repack_note` | [RepackNote](products/bonds.md#repacknote) | `bonds/repack_note` |
| `bond_option` | [BondOption](products/bonds.md#bondoption) | `bonds/bond_option` |
| `bond_future`, `bond_future_position` | [BondFuturePosition](products/bonds.md#bondfutureposition) | `bonds/bond_future` |
| `bond_future_option`, `bond_future_option_from_template`, `weekly_bond_future_option_from_template` | [BondFutureOption](products/bonds.md#bondfutureoption) | `bonds/bond_future_option` |
| `bond_forward` | [BondForward](products/financing.md#bondforward) | `financing/bond_forward` |
| `bond_total_return_swap`, `bond_basket_total_return_swap` | [BondTotalReturnSwap](products/financing.md#bondtotalreturnswap) | `financing/bond_trs` |
| `money_market` | [MoneyMarket](products/financing.md#moneymarket) | `rates/money_market_deposit` |
| `callable_money_market` | [CallableMoneyMarket](products/financing.md#callablemoneymarket) | `financing/loan` |
| `fee` | [Fee](products/financing.md#fee) | `financing/fee` |
| `credit_default_swap` | [CreditDefaultSwap](products/credit.md#creditdefaultswap), [ConfiguredCds](products/credit.md#configuredcds) | `credit/cds` |
| `index_credit_default_swap` | [IndexCreditDefaultSwap](products/credit.md#indexcreditdefaultswap) | `credit/index_cds` |
| `credit_default_swap_option` | [CreditDefaultSwapOption](products/credit.md#creditdefaultswapoption) | `credit/cds_option` |
| `cdo_tranche` | [CdoTranche](products/credit.md#cdotranche) | `credit/cdo_tranche` |
| `nth_to_default_swap` | [NthToDefaultSwap](products/credit.md#nthtodefaultswap) | `credit/nth_to_default` |
| `credit_linked_note` | [CreditLinkedNote](products/credit.md#creditlinkednote) | `credit/credit_linked_note` |
| `credit_linked_swap` | [CreditLinkedSwap](products/credit.md#creditlinkedswap) | `credit/credit_linked_swap` |
| `credit_linked_money_market` | [CreditLinkedMoneyMarket](products/credit.md#creditlinkedmoneymarket) | `financing/loan` |
| `zero_coupon_inflation_swap` | [ZeroCouponInflationSwap](products/inflation.md#zerocouponinflationswap) | `inflation/zero_coupon_inflation_swap` |
| `yoy_inflation_swap` | [YoyInflationSwap](products/inflation.md#yoyinflationswap) | `inflation/yoy_inflation_swap` |
| `zero_coupon_inflation_cap_floor` | [ZeroCouponInflationCapFloor](products/inflation.md#zerocouponinflationcapfloor) | `inflation/inflation_caps_and_floors` |
| `yoy_inflation_cap_floor` | [YoyInflationCapFloor](products/inflation.md#yoyinflationcapfloor) | `inflation/inflation_caps_and_floors` |
| `equity_option` | [EquityOption](products/equity.md#equityoption) | `equity/equity_option` |
| `basket_option` | [BasketOption](products/equity.md#basketoption) | `equity/basket_option` |
| `equity_total_return_swap`, `equity_basket_total_return_swap` | [EquityTotalReturnSwap](products/equity.md#equitytotalreturnswap) | `equity/equity_total_return_swap` |

These are readings, not trades, and have no card.

| Function | Returns | Example |
|---|---|---|
| `cme_conversion_factor`, `eurex_conversion_factor`, `eurex_btp_conversion_factor`, `eurex_chf_conversion_factor`, `ice_gilt_conversion_factor` | an exchange's conversion factor for a deliverable | `bonds/bond_future` |
| `listed_future_id` | a listed-future contract code read into `(exchange, root, year, month)` | `bonds/bond_future` |

Repos and securities loans are template verbs:
`hlx.templates.get("USD-GC-REPO").repo(...)`, see `financing/repo`.

## Legs and schedules

A nonstandard trade is built from legs: `hlx.legs.fixed_rate_leg`,
`overnight_leg`, `ibor_leg`, `cms_leg`, `cpi_leg` and their single-coupon
forms, over a `hlx.dates.schedule(...)`. See `cashflows/legs_and_coupons` and
`foundations/schedules`.

## What an instrument answers

```python
stated.product()                          # 'OvernightIndexedSwap'
stated.market_data_needs()                # [('discount', 'USD'), ('projection', 'USD-SOFR')]
stated.fixings_needed(valuation)          # the prints a seasoned trade needs
stated.npv(market)
stated.par_rate(market)
flows = stated.cashflow_records(market)   # one row per coupon; `pv` sums to the value
```
