# Financing and cash products

Each card follows [the card format](../products.md#how-to-read-a-card). The build blocks
on this page run in order after the setup block and need no market. To value a
trade, compose the named [market template](../market_templates.md) and call
`trade.npv(market)`. All terms and identifiers are illustrative.

## Pricing from terms

In `financing/repo` establish collateral, cash direction, term, haircut and
rate convention. Build the cash discount curve and repo spread curve from
term rates. Check for a security-specific spread and any intervening income.
Report opening and closing cash amounts with their dates and the financing
NPV in the cash currency. Distinguish repo spread sensitivity from curve
DV01. Flag missing special rates and confirm assumptions before using GC.

A repo curve is keyed by what finances on it: a currency code for general
collateral, or a bond's key for a special. `with_repo_spread(key, spread,
base)` marks it as a spread to a base curve such as `discount(USD)` or
another repo curve. Repos and securities loans are template verbs on a repo
template such as `USD-GC-REPO`.

## USD financing risk

Use `book.risk().financing_risk(opening=opening_market)` for a USD table
on the risk frame, or `book.financing_risk(opening=opening_market)` to read
it directly. Pool and cache frames support the same call. The report values
financing positions on demand, in booking order, with signed quantities.
Duplicate IDs stay separate. Other positions are skipped.

Supply a market snapshot for the common opening date of the positions.
Opening balances use that snapshot's FX. Each mark uses its own market's
USD conversion under the trade's collateral convention. If the opening market
is omitted, the report assumes a zero initial mark and uses current FX for
opening amounts. Missing required FX raises a pricing error.

- `dirty_value` is the opening underlying value, the contractual dirty strike
  for a bond forward, or principal for a cash loan. Tri-party collateral uses
  the opening market. `funding_amount`, `financed_amount` and `upfront_amount`
  show contractual funding, interest-bearing principal and upfront capital.
- `independent_amount` shows cash IA in USD. For TRS, `collateral_received`
  shows the same amount. For securities loans it reports signed opening cash
  collateral, positive for the security lender. This cash already enters
  funding and is counted once in `cash_out`.
  The input fraction stays on the TRS. A repo haircut affects the advance
  and does not count as IA. Cash lent is positive and borrowing is negative.
- `cash_out` is opening funding less IA. `mtm_move` is the change in the USD
  trade mark after removing principal or upfront capital already included
  in a balance after settlement. `exposure` adds that move to `cash_out`.
  Final settlement offsets remaining cash out so exposure closes at zero.
- Coverage includes bond and equity TRS, repos including open and tri-party,
  securities loans, bond forwards, asset swaps, money-market loans and
  deposits including callable and credit-linked variants, and fees. Fees,
  forwards and noncash securities loans have no opening cash advance.

### Combined USD risk report

Call `book.financing_report(market, opening=opening_market)` or
`portfolio.financing_report(market, by="counterparty", counterparties={"T": "A"})`.
These calls use explicit snapshots, with the same opening and margin conventions
as `financing_risk`. Each row has one `measure` and a signed USD `value`.
Filter by measure before summing. The balance rows appear once per position.
`npv` is the current USD mark, including the signed quantity.

The default `by="trade"` retains duplicate IDs with a one-based financing
position number. Use `book`, `counterparty`, `book_counterparty` or `total`
to aggregate. Book grouping uses the book name. A counterparty override
takes precedence over a repo's own counterparty. Counterparty groups require
a name for every included position. IDs used in overrides or margin balances
must be unique across the report. Calls are calculated per position before
summing. This is not a netting agreement calculation.

- `repo_dv01`, `discount_dv01` and `funding_dv01` are signed changes for a
  one basis point increase on the repo, discount and named projection curves.
  Funding projected on the discount curve contributes to that curve.
  `security_spread01` shifts a security spread. `cs01` shifts credit hazard.
  Each curve keeps its own pillar `date` and `tenor` in calendar days.
  Undated levels have blank tenors. For exogenous flat quotes the report
  uses a central difference of the quoted rate with a step of 0.000001.
- `fx_delta` is USD per unit of the named FX quote. Keep different pairs separate.
- `bond_dv01` and `bond_cs01` revalue the standalone underlying at signed
  face, including basket weights. Repo collateral is positive for a cash
  lender. Credit risk requires a tagged issuer. These are separate diagnostics
  and adding them to contract risk would double count the underlying.
- `funding_spread01` reprices the contract after raising the repo rate,
  floating spread or TRS funding margin by one basis point. `haircut01`
  changes the haircut by one basis point at fixed face and price on bilateral
  repos and implicitly financed partial bond swaps. Near 100% it uses the
  negative of a downward step. Inapplicable measures and zero flat changes
  are omitted.

### Daily financing P&L

Call `book.financing_pnl(opening, closing)` with two dated market snapshots.
The report works without a market data source. It uses USD even when the
book reports in another currency. It preserves booking order and duplicate
IDs and skips trades already fully unwound at the opening close. Use a book
containing the event histories so a full unwind remains visible.

Check each row using
`total_pnl = closing_mtm - opening_mtm + contractual_cash + unwind_amount`.
The opening and closing marks use the quantities effective at those closes.
The cash column follows the book's payment conventions, including opening
exchanges, with quantities at payment and conversion at opening FX.
Supply any required settlement observations on the snapshots.

The additive columns from `bond_price` through `residual` provide a second
way to obtain the same total. Do not add the four reconciliation inputs
again.

- The first step rolls opening curves to the closing date using implied
  forwards, holds dated simple repo spreads over their bases, and includes
  published closing fixings. For bond TRS, `accrued_coupon` measures earned
  income over the bond settlement window, adding back detached coupons.
  `bond_price` is the remaining return-leg movement including reset cash.
  It also reports bond forward carry and optional repo security mark changes.
  It is a contribution to P&L, not a quoted clean price.
- `coupon_payment` includes coupon principal paid separately or at reset.
  `coupon_mark` tracks the change in its discounted receivable.
  `reinvestment` combines the change in the interest receivable and any
  reinvestment interest paid. Buy/sell-back coupons and their growth
  reduce the lender's repayment.
- `funding_accrual` includes earned interest and the release of accrued
  balances at payment. `funding_revaluation` gives the remaining funding
  carry under the selected valuation convention. `other_carry` includes
  capital exchanges and their marks, and groups the carry of other financing
  products such as securities loans and money-market trades.
- Sequential repricing replaces repo, discount and projection curves, then
  FX spots. The contributions are `repo_curve`, `discount_curve`,
  `projection_curve` and `fx`. The later step receives any interaction.
  For example, a bond repricing caused by a discount curve change appears
  in `discount_curve`. Other market changes and rounding appear in `residual`.
- `realized_unwind` is the agreed USD amount less allocated cost basis.
  `basis_adjustment` is that basis less the opening mark of the closed
  units. Recognition occurs on the effective date. The later transfer of
  cash generates no second gain. Lifecycle events are a work in progress
  and are subject to change.

### Partial and full unwinds

> **Lifecycle events are a work in progress and are subject to change.**

Each `hlx.Trade` owns its financing history. For example, close USD 25 of
a USD 100 reverse repo for USD 25.50 including accrued interest with
`reduced = book["R"].lifecycle.unwind(effective_date="2026-02-10",
settlement_date="2026-02-12", notional=25, settlement_usd=25.5,
cost_basis_usd=25)`. The original trade and book stay unchanged. Omit
`notional` to unwind the remaining units.

- `reduced.quantity` is the latest signed quantity. Read the initial quantity
  from `reduced.lifecycle.original_quantity`. Use `reduced.lifecycle.at(as_of=day)`
  for the trade through a particular close, or `None` after full termination.
  `reduced.lifecycle.events(as_of=day)` keeps the event history even at zero units.
- Use `hlx.Book([reduced])` to carry the trade history into a new book.
  To replace a unique booking in a larger book, pass the updated trade
  in place of the original when constructing the new book. Calling
  `extend([reduced])` appends another position. Passing only the unpacked
  ID, instrument and quantity creates a fresh booking. Book valuation and financing risk use the quantity
  effective on the market date.
- Use `history = book.financing_lifecycle()` to read events across the book.
  `history.unwind("R", ...)` returns a new history with the same trade-level
  change. The ID lookup requires one match. Trades sharing an ID can each
  be unwound directly via `trade.lifecycle`.
- Enter a positive position amount across the booked quantity. For repos
  (including reverse, open and tri-party) use near-leg cash after haircut.
  For bond TRS and bond forwards use bond face in the asset currency.
  For equity TRS use funding notional. The remaining quantity preserves
  the original sign. The report shows the notional currency separately.
- Enter events in effective-date order for each trade. Events on the same day apply in entry order. Settlement may be
  on or after the effective date.
- `history.book_at(as_of=day)` applies events through that close and removes fully
  unwound positions. Other bookings and book conventions are preserved.
  Use a market snapshot for that day to value the remaining positions.
  Pass the inception market to `financing_risk(opening=...)` for the
  remaining quantity's opening cash out and MTM movement.
- `history.events(as_of=day)` reports only events effective by that close.
  Supply signed USD amounts for the closed slice, positive for receipts
  and long cost basis, negative for payments and short basis. Realized
  P&L is settlement minus allocated basis on the effective date. In the
  example this gives USD 0.50, with USD 25.50 pending until February 12.
  The report assumes cash settles on its due date.
- Unwind cash is separate from the reconstructed book's NPV, P&L and
  exposure. Include residual coupon or collateral settlements in the
  agreed amounts as appropriate. Daily financing P&L recognizes unwind
  amounts at their effective date. No payments are executed.

### Market closeout and successor terms

Use `trade.lifecycle.unwind_at_market(market, notional=25, cost_basis_usd=25)`
for a model closeout at the market date. It takes the signed USD mark of the
closed units under the trade's valuation convention. A later `settlement_date`
divides that mark by the USD discount factor to settlement. Supply allocated
basis explicitly. Use `unwind` for a separately agreed amount.

- `trade.lifecycle.extend_repo(end)` moves a term repo's far date and keeps
  interim interest dates. `reprice_repo(rate=...)` or `reprice_repo(spread=...)`
  restates the entire fixed or floating contract. These replacements retain
  existing unwind events. Keep the original for historical terms.
- `trade.lifecycle.roll_repo(end, rate=...)` starts a successor on the old
  maturity with unchanged cash and collateral. Use `spread` for a floater.
  The new term pays at its end.
- `trade.lifecycle.reset_trs(day, [99.5], funding_margin=0.003)` starts a
  successor at an interior scheduled reset. Supply clean bond prices per
  100 or equity levels in constituent order. Cross-currency swaps require
  the new contractual `fx_rate`. A bond swap accepts a new `haircut` or
  `funding_notional`. Fully funded pass-throughs have no funding reset.

Rolls and resets start with the remaining signed quantity and a fresh unwind
history. Keep the predecessor for historical events and account for its cash
separately, including any delayed or reinvested coupons. The events table
records unwinds only. Lifecycle events are a work in progress and are subject
to change.

### Variation margin at a call date

Pass `margin=hlx.MarginAgreement(counterparty_threshold=10, own_threshold=5,
minimum_transfer=20)` to either financing report. Each position uses these
terms independently. Use `trade_margin={"T1": other_agreement, "T2": None}`
to replace terms or disable calls for a position. These settings apply only
to this report. With no terms, calls are zero. All keyed inputs require unique
financing trade IDs.

Supply `variation_margin` and `pending_margin` as dictionaries of USD totals
per position after quantity and FX conversion. Positive amounts are receipts
and negative amounts are postings. Both balances default to zero.

- `exposure` is gross of variation margin and already includes contractual IA.
- `net_exposure` subtracts settled `variation_margin` from `exposure`.
- `margin_call` is the signed amount needed to bring settled plus pending
  balances to the target. Positive exposure above the counterparty threshold
  requires a receipt of the excess. Negative exposure beyond the own threshold
  requires posting the excess. Inside the thresholds the target is zero.
  Transfer the full difference when its magnitude meets the minimum.

For example, USD 160 exposure with 100 received and 30 pending leaves 60
net exposure. With the terms above the target is 150 and the call is 20.
Calls do not settle automatically. Use the trade's IA and supply balances
separately. Agreement IA, initial balance and timing must retain their defaults.
For netting sets and settlement schedules use the exposure profile workflow.

## Setup

```python
import datetime as dt
import helixio as hlx

valuation = dt.date(2026, 11, 2)
```

## Bond financing

### BondForward

<!-- generated:start BondForward -->
**Build.** `product()` reports `BondForward`. Built from stated terms: no trade template applies to this construction.

```python
bond = hlx.products.fixed_rate_bond("USD", dt.date(2025, 5, 15), dt.date(2035, 5, 15), coupon=0.045,
                                    frequency="semiannual", day_count="ACT/ACT.ICMA")

trade = hlx.products.bond_forward(bond, notional=10e6, strike=103.0, forward_date=dt.date(2027, 6, 1),
                                  settlement_date=dt.date(2027, 6, 1), repo_key="USD")
```

**Market needs.** `discount(USD)`, `repo(USD)`

**Market template.** `USD-OIS + BOND-REPO`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `repo(USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `REPO01`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `financing/bond_forward`

**Notes.** A forward on a bond against a locked strike, paying notional x (forward price - strike) / 100 at
delivery. The forward price carries the bond on the repo curve named by `repo_key` with money-market
simple interest. Interim coupons use `coupon_discounting="repo"` by default.
Choose `"csa"` to discount them on the collateral curve. Both options also accept
members of `hlx.bonds.CouponDiscounting`. Principal repayments always use repo.
The payoff discounts on the currency's curve. The strike is clean unless the contract says dirty.

### BondTotalReturnSwap

<!-- generated:start BondTotalReturnSwap -->
**Build.** `product()` reports `BondTotalReturnSwap`. Built from stated terms: no trade template applies to this construction.

```python
bond = hlx.products.fixed_rate_bond("USD", dt.date(2025, 5, 15), dt.date(2035, 5, 15), coupon=0.045,
                                    frequency="semiannual", day_count="ACT/ACT.ICMA")

resets = [dt.date(2026, 11, 4), dt.date(2027, 2, 4), dt.date(2027, 5, 4), dt.date(2027, 8, 4), dt.date(2027, 11, 4)]
trade = hlx.products.bond_total_return_swap(bond, notional=10e6, initial_price=103.0, reset_schedule=resets,
                                            repo_key="USD")
```

**Market needs.** `discount(USD)`, `repo(USD)`, `repo_basket(USD)`

**Market template.** `USD-OIS + BOND-REPO`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `repo(USD)`, `repo_basket(USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `REPO01`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `financing/bond_trs`

**Funding structure.** Both bond and basket TRS accept `subproduct` as a string or
`hlx.products.TrsFunding` member. Use `hlx.bonds.trs_funding(trade)` for the
opening dirty value, upfront cash, funding amount and interest-bearing balance.
Dirty value includes accrued interest at each bond's opening settlement.

- `"partially_funded"` (`PartiallyFunded`, default) posts the haircut fraction
  at the start and returns it at termination. The receiver pays interest on
  dirty value times (1 − haircut). The default haircut is zero. A single-bond
  trade can instead specify `funding_notional` directly.
- `"fully_funded"` (`FullyFunded`) pays the full dirty value up front. Coupons
  and principal pass through on their payment dates. The remaining dirty bond
  value is delivered once at termination. No periodic price differences or
  interest are due. A repo key is only needed for repo reinvestment.

**Cross-currency funding.** For a USD bond or basket financed in EUR, pass
`funding_currency="EUR", fx_rate=0.92`. The opening rate is EUR per USD.
The underlying basket must still use one currency. Both legs settle in EUR.
The swap converts the opening dirty value at the contract rate before applying
a haircut or IA. A stated `funding_notional` is already in EUR. Funding stays
fixed as the asset resets. The USD financing report translates the original
asset and the EUR funding balance independently.

The bond price uses the USD discount and carry curves. The return for each
reset is the ending clean price times ending FX less the starting clean
price times starting FX, scaled by face divided by 100. The first reset
starts at the contractual price and FX. Future rates follow covered interest
parity. For `funding_discounting="repo"` pin a separate repo curve under
the funding currency code, here `EUR`. Otherwise funding discounts on its
currency curve.

Paid coupons fix FX on the original coupon date even with a payment gap.
Deferred coupons convert at reset and reinvested coupons at their payment
horizon. Use `fx_settlement_days=2` for a T+2 FX index. The default is zero.
Positive lags use `fx_calendar` (default `WEEKDAYS`). The fixing date stays
unchanged. The default index for USD and EUR is `FX-EURUSD` (USD per EUR).
Either pair direction is accepted through `fx_index`. Past FX fixings on
unpaid coupons must be supplied through `market.with_fixings`.

**Independent amount.** Set `independent_amount` to a fraction of contractual
funding from 0 to 1 (default 0). The funding provider receives this cash as
collateral. With funding of 100 and `independent_amount=0.20`,
`hlx.bonds.trs_funding(trade)` reports `collateral_received` of 20 and
`cash_out` and opening `exposure` of 80 each. If a haircut lowers funding to
90, the same percentage gives 18 collateral and 72 exposure. These figures
are for reporting only. The funding balance, interest, NPV and scheduled
payments stay unchanged.

**Current exposure.** Pass the signed cumulative MTM move since inception
in funding currency to `hlx.bonds.trs_funding(trade, mtm_move=5.0)`. Initial
`cash_out` stays at 80. A move of +5 gives exposure of 85 and a move of
−5 gives 75. Omitting the move gives opening exposure.

**Notes.** For partial funding the receiver earns the clean price change and coupons and pays funding.
The bond uses repo carry. Choose `coupon_discounting="repo"` or `"csa"` to remove
interim coupons from the forward price. Separately, `coupon_treatment` accepts
`hlx.products.TrsCouponTreatment` or its string codes.

- `"deferred"` pays the original coupon at reset and defaults on partial trades.
- `"paid"` passes it through on receipt. `coupon_payment_gap` defaults to zero.
  Positive gaps count business days on `coupon_payment_calendar` (default `WEEKDAYS`).
- `"reinvested"` grows the coupon to `reinvestment_horizon="next_reset"` (default)
  or `"maturity"`. The enum equivalents are `ReinvestmentHorizon.NextReset` and
  `ReinvestmentHorizon.Maturity`. Future coupons grow on each bond's repo curve.
  A contractual `reinvestment_rate` uses simple ACT/360 and also values past coupons.
  Do not infer historic growth from a current curve.

Funding projects from the named index or the collateral curve if unnamed.
Fixed funding uses `funding_rate` for a single bond or zero gearing with a margin.
`funding_discounting` accepts `"csa"` (default) or `"repo"`. `funding_valuation`
accepts `"mtm"` (default) or `"accrual"`. Accrual reports only elapsed interest on
the current period, using the fixed rate or the known period fixing. The return
leg remains marked to market and fair margin always uses discounted funding.
An explicit trade mode overrides `Book(trs_funding_valuation=...)`.
For partially funded swaps, set `reset_price_index="BOND-UST"` on a single
bond or `reset_price_indices=["BOND-A", "BOND-B"]` in basket order. Publish
clean prices per 100 with `market.with_fixings([("BOND-UST", reset, 101.25)])`.
The initial strike and FX remain contractual. For the active period, a published
reset price takes precedence on the reset date and is required afterwards.
Foreign funding also requires the reset FX fixing in the named pair direction.
Use `trade.fixings_needed(day)` to identify past observations. Without price
indices, restate the swap from the last reset. Fully funded swaps have no
periodic price resets.

Across closes, book P&L uses available bond prices, FX and funding rates
for settled cash. By default, missing closing observations use the opening
forecast. Carry projections always use the first market.

Set `require_settlement_fixings=True` to fetch observations for payments
after the opening close through the ending close and fail on missing data.
Use `hlx.bonds.trs_settlement_fixings(trade, start, end)` to list the series
and dates for that payment window. A delayed paid coupon uses its original
FX observation date, which can precede the window. Partially funded trades
need a named clean price series per bond and a funding index for floating
rates. Fully funded trades retain a curve-based terminal bond value and
require only applicable FX observations. Credit-contingent trades do not
support this option.

The upfront amount leaves PV after opening. After the final reset a delayed
coupon stays in USD exposure until it pays.

### Repo

<!-- generated:start Repo -->
**Build.** `product()` reports `Repo`. Conventions come from the trade template `USD-GC-REPO`.

```python
bond = hlx.products.fixed_rate_bond("USD", dt.date(2025, 5, 15), dt.date(2035, 5, 15), coupon=0.045,
                                    frequency="semiannual", day_count="ACT/ACT.ICMA")
gc = hlx.templates.get("USD-GC-REPO")

trade = gc.repo(valuation, "3M", side="repo", collateral=bond, price=101.50, rate=0.0390, face=20e6)
```

**Market needs.** `discount(USD)`, `repo(USD)`

**Market template.** `USD-OIS + BOND-REPO`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `repo(USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `REPO01`
<!-- generated:end -->

**FpML.** Read from [`repo`](../fpml.md#repo).

**Example.** `financing/repo`

**Notes.** Cash against a bond to a far date. `side` is `"repo"` to borrow cash or `"reverse"` to lend it. Supply
`price` per 100 on the margin basis (dirty by default). Choose either `haircut` or
`margin_ratio`. A decimal haircut of 0.02 advances 98% of collateral value,
equivalent to a margin ratio of 1/0.98. A ratio of 1.02 advances 1/1.02.
Omitting both advances the full value. Specifying `cash` instead of `face`
solves for the collateral face. Cross-currency sizing uses the contractual FX rate.
The default `valuation="net_cash"` discounts cash flows on the repo curve and
includes the opening exchange until it settles. `"outstanding_cash"` excludes the
opening exchange. `"accrual"` reports principal plus interest since the last payment.
The latter two support `include_security_leg=True` to offset the dirty collateral mark.
A trade setting overrides `Book(repo_valuation=...)`. Both accept strings or
`hlx.products.RepoValuation` members. Use `hlx.bonds.package_par_rate` for the
break-even rate of the bond and repo package.

A coupon paid during a classic repo is passed back and in a buy/sell-back it is
netted into the repurchase price. `hlx.bonds.repo_margin` and `hlx.bonds.package_value` read the
margin and the package beside the value. From the repayment date onward,
exposure, collateral value, required margin and excess are zero. A bilateral
repo retains its contractual haircut. For floating rates, `fixings_needed(date)`
lists past overnight observations for unpaid interest periods. Each interim
payment clears the observations for its period. A repo spread is fitted only to term repos quoted from its
reference date.

**Cash variation margin.** Use `hlx.bonds.repo_margin_call(trade, market,
price=98, balance=15000, pending=4000, threshold=1000, minimum_transfer=500)`.
All cash amounts use the funding currency. Positive amounts are receipts or
cash held by the desk. Negative amounts are payments or cash posted. The
optional price is per 100 of face. Omit it to mark from curves or for a basket.

The reverse repo target is required collateral less its marked value, with
the repo side taking the opposite sign. Reduce the magnitude by the symmetric
threshold, floored at zero. Subtract settled balance and signed pending cash.
Transfer the full difference if it meets the minimum. All four inputs default
to zero. Before opening and from repayment, target zero and clear the net
balance regardless of the minimum. An open repo continues until terminated.

For a reverse repo with 1 million required and 980,000 marked, the example
targets 19,000. The desk holds 15,000 and expects 4,000, so the transfer is
zero. `projected_balance` assumes all transfers settle. `residual` is the
signed gap left after that settlement, including the threshold. This calculation
does not book cash or change NPV. After settlement, move the amount from
pending to balance once.

**Collateral substitution.** Use
`hlx.bonds.substitute_repo_collateral(trade, collateral=new_bond, face=nominal, repo_key="USGC")`
for classic term or open repos. The new bond must use the same collateral
currency. The cash amount, haircut and interest schedule stay fixed. Omit
`repo_key` to retain the existing financing keys. For a tri-party basket use
`hlx.bonds.reallocate_repo(trade, [(new_bond, nominal, 0.02)])` with the
full replacement allocation. Keep the original snapshot for earlier dates.
Recalculate the call on the replacement with the existing cash balance.

### OpenRepo

<!-- generated:start OpenRepo -->
**Build.** `product()` reports `OpenRepo`. Conventions come from the trade template `USD-GC-REPO`.

```python
bond = hlx.products.fixed_rate_bond("USD", dt.date(2025, 5, 15), dt.date(2035, 5, 15), coupon=0.045,
                                    frequency="semiannual", day_count="ACT/ACT.ICMA")
gc = hlx.templates.get("USD-GC-REPO")

trade = gc.repo(valuation, "open", side="repo", collateral=bond, price=101.50, rate=0.0393, face=20e6)
```

**Market needs.** `discount(USD)`, `repo(USD)`

**Market template.** `USD-OIS + BOND-REPO`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `repo(USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `REPO01`
<!-- generated:end -->

**FpML.** Read from [`repo`](../fpml.md#repo).

**Example.** `financing/repo`

**Notes.** Pass `"open"` as the end to keep the booked rate and roll the assumed date
of repayment to the first business day after the later of start and market date.
Margin, package value and package par rate use the same end date. The roll
creates no repayment in realized cash. Floating repos need the overnight
fixings since the opening date.

Once both sides agree on a business day after start and before collateral
maturity, use `closed = hlx.bonds.terminate_repo(trade, "2026-11-03")`.
Replace the open position with this dated repo for settlement and P&L.
The original trade remains open.

### SecuritiesLoan

<!-- generated:start SecuritiesLoan -->
**Build.** `product()` reports `SecuritiesLoan`. Conventions come from the trade template `USD-GC-REPO`.

```python
bond = hlx.products.fixed_rate_bond("USD", dt.date(2025, 5, 15), dt.date(2035, 5, 15), coupon=0.045,
                                    frequency="semiannual", day_count="ACT/ACT.ICMA")
gc = hlx.templates.get("USD-GC-REPO")

trade = gc.securities_loan(dt.date(2026, 11, 4), dt.date(2027, 2, 4), side="lend", security=bond, price=101.50,
                           face=10e6, fee=0.004)
```

**Market needs.** `discount(USD)`, `repo(USD)`

**Market template.** `USD-OIS + BOND-REPO`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `repo(USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `REPO01`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `financing/securities_loan`

**Notes.** A bond lent (`"lend"`) or borrowed (`"borrow"`) on a face amount at a price, for a fee a year on its dirty
value. The fee accrues daily and is paid on each of `interest_dates` and at the end. With `rebate`
the loan is against cash at that rate, which is the repo at the rebate on the same dates. Without it
the loan is against other securities.

For cash collateral, pass `rebate=0` for a zero rebate. Choose a decimal
`haircut` or `margin_ratio`. As for a repo, a 10% haircut on 100 of securities
sets cash collateral to 90. The fee still accrues on the full dirty value.
Use `hlx.bonds.repo_margin` and `hlx.bonds.repo_margin_call` on cash-backed
loans to mark the security against cash plus accrued rebate in funding currency.

`fee_valuation="mtm"` discounts unpaid fees on the CSA curve by default.
Use `fee_discounting="repo"` for the financing curve. With
`fee_valuation="accrual"`, only elapsed days since the last payment count,
at today's dirty value without discounting. The accrued balance resets on
each fee date. These settings leave contractual settlements and rebate pricing
unchanged. Both inputs also accept `hlx.products.FundingValuation` and
`hlx.products.FundingDiscounting` members respectively.

`trade.cashflow_records(market)` shows a Fee row for each remaining nonzero
fee payment in MTM mode. Accrual shows an `AccruedFee` balance without a
payment date. The fee uses each day's forward dirty value and today's dirty
value for elapsed days of an unpaid period. Amounts are unsigned on fee
rows. Direction and PV show the desk's side. Cash collateral adds opening
principal, rebate interest and repayment. Book P&L projects payments from
the first close and excludes informational manufactured coupons.

Cash and noncash loans both report a `ManufacturedCoupon` when the borrower
owes the lender a coupon. A return during the ex-dividend period can leave
that payment outstanding after the securities have been returned. Filter out
rows with direction `Informational` when summing PV. The coupon is already
reflected in the daily dirty prices used for fees. See step 8 of the example.

### TriPartyRepo

<!-- generated:start TriPartyRepo -->
**Build.** `product()` reports `TriPartyRepo`. Conventions come from the trade template `USD-GC-REPO`.

```python
bond = hlx.products.fixed_rate_bond("USD", dt.date(2025, 5, 15), dt.date(2035, 5, 15), coupon=0.045,
                                    frequency="semiannual", day_count="ACT/ACT.ICMA")
gc = hlx.templates.get("USD-GC-REPO")

trade = gc.tri_party_repo(dt.date(2026, 11, 4), dt.date(2027, 2, 4), side="reverse", cash=10e6,
                          repo_key="USD", allocation=[(bond, 6e6, 0.02), (bond, 5e6, 0.05)], rate=0.0390)
```

**Market needs.** `discount(USD)`, `repo(USD)`, `repo_basket(USD)`

**Market template.** `USD-OIS + BOND-REPO`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `repo(USD)`, `repo_basket(USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `REPO01`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `financing/tri_party_repo`

**Notes.** Cash lent or borrowed at a rate or spread under a collateral `repo_key`, which names the repo curve key,
against an allocation of `(bond, face, haircut)`. The cash leg values as a plain repo's does. The
basket is the allocation the caller states: the agent's eligibility and substitution rules are not
modelled. Use `interest_dates` for interim fixed or floating funding payments.
A trade's `valuation` overrides the book's `repo_valuation`. It accepts
`hlx.products.RepoValuation` or `"net_cash"`, `"outstanding_cash"` and `"accrual"`.

`hlx.bonds.tri_party_allocation(trade, market)` returns one row per holding
in allocation order. Dirty prices are per 100 of face. Each eligible value
equals the collateral value times one minus the holding's haircut. The sum
of eligible values less exposure equals the excess in `hlx.bonds.repo_margin`.
Repayment releases the basket and leaves an empty allocation report.
Reallocation preserves the interest dates and trade valuation setting.

## Cash

### MoneyMarket

<!-- generated:start MoneyMarket -->
**Build.** `product()` reports `MoneyMarket`. Built from stated terms: no trade template applies to this construction.

```python
schedule = hlx.dates.Schedule.from_dates([dt.date(2026 + i, 11, 4) for i in range(6)])
loan = hlx.products.money_market(schedule, "USD", kind="loan", direction="lend", notional=25e6, rate=0.0525,
                                 day_count="ACT/360")
trade = loan
```

**Market needs.** `discount(USD)`

**Market template.** `USD-OIS`

**Recipe.** `USD` builds `discount(USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** Read from [`termDeposit`](../fpml.md#termdeposit).

**Example.** `rates/money_market_deposit`, `financing/loan`

**Notes.** A deposit or loan over a stated schedule. `kind` is `"deposit"` or `"loan"` and `direction` says who
holds the cash. A fixed one pays `rate`; a floating one pays `index` plus `spread`. Principal is
repaid at maturity or in instalments. The lender's value is the discounted repayments less the
principal handed over. A deposit template's `money_market` verb drafts one from a tenor with the
template's start lag and day count. A floating loan needs its index projection and, once started, its
fixings.

### CallableMoneyMarket

<!-- generated:start CallableMoneyMarket -->
**Build.** `product()` reports `CallableMoneyMarket`. Built from stated terms: no trade template applies to this construction.

```python
schedule = hlx.dates.Schedule.from_dates([dt.date(2026 + i, 11, 4) for i in range(6)])
loan = hlx.products.money_market(schedule, "USD", kind="loan", direction="lend", notional=25e6, rate=0.0525,
                                 day_count="ACT/360")

trade = hlx.products.callable_money_market(loan, [{"date": dt.date(2028, 11, 6), "price": 100.0, "kind": "call"},
                                                  {"date": dt.date(2029, 11, 5), "price": 100.0, "kind": "call"}])
```

**Market needs.** `discount(USD)`, `hull_white(USD)`

**Market template.** `USD-OIS + HULL-WHITE`

**Recipe.** `USD` builds `discount(USD)`. Bound by the template outside a recipe: `hull_white(USD)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`, `MARKET_VEGA`
<!-- generated:end -->

**FpML.** No FpML route.

**Example.** `financing/loan`

**Notes.** A deposit or loan with a prepayment schedule of `{"date": ..., "price": ..., "kind": ...}` entries, `"call"` for the
borrower's right to prepay and `"put"` for the lender's. Priced on a one-factor Hull-White lattice,
so the market needs the model parameters. A floating loan's basis to its index is deterministic on
the lattice. There is no option-adjusted spread quote on a credit-tagged or undrawn loan.

### Fee

<!-- generated:start Fee -->
**Build.** `product()` reports `Fee`. Built from stated terms: no trade template applies to this construction.

```python
trade = hlx.products.fee("EUR", dt.date(2027, 1, 15), amount=-180_000.0)
```

**Market needs.** `discount(EUR)`

**Market template.** `EUR-DUAL`

**Recipe.** `EUR` builds `discount(EUR)`.

**Measures.** `NPV`, `DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `PAR_DV01`, `PAR_LADDER`
<!-- generated:end -->

**FpML.** Read from [`bulletPayment`](../fpml.md#bulletpayment).

**Example.** `financing/fee`

**Notes.** One cash amount on a date, discounted on the curve of its currency's collateral. A positive amount is
received. It accrues nothing and fixes on nothing. Once its payment date is before the valuation
date it is worth nothing. FpML fees, premiums and additional payments book as this product beside
the trade they belong to.
