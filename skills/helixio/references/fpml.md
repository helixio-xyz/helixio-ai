# FpML

The reader takes FpML 5 confirmation-view documents and books the trades in
them. It maps a closed list of product elements. A feature it does not map,
and that would change the economics, is refused by name. It is never
defaulted. A document in another namespace is refused whole.

This page lists what is read and what is refused. If this page and the
installed library disagree, the reader's own refusal message is authoritative.

## Booking from documents

Three entry points, all taking the document text:

- `hlx.Book.from_fpml(documents, party=...)` books every trade of every
  document and returns an `FpmlBook` holding the `book` and its `refusals`. A document is its text, or a
  `(label, text)` pair. The label names the document in the refusals, so a
  file name is a good one.
- `hlx.fpml.read_all(text, party=...)` reads every trade of one document
  without booking. It returns one entry per trade: an `FpmlTrade`, or the
  `ValueError` that trade's refusal would raise, not raised.
- `hlx.fpml.read(text)` reads the first trade of one document as the first
  party the document declares. It takes no caller inputs and raises
  `ValueError` on a refusal.

`from_fpml` and `read_all` take the same four caller inputs, all keywords:

| Input | What it is | Shape | Needed by |
|---|---|---|---|
| `party` | The reporting party: the side every leg is read from. | A string: the party's `id` attribute or any of its `partyId` values. Omitted, the first party in the document reports. | Every element. |
| `counterparties` | The counterparty master. Each trade discounts under its counterparty's CSA. | A list of `hlx.Counterparty(key, csa)`. The key is matched against the counterparty's `id` and `partyId` values; the CSA is an overnight index code. | Optional for every element. |
| `credit` | The credit identity of each reference entity. | A dict from the entity's `entityId` or `entityName` to `"ENTITY/SENIORITY/DOCCLAUSE/CCY"`. | `creditDefaultSwap`, `creditDefaultSwapOption` on a single name. |
| `securities` | The security master a bond reference resolves in. | A dict from an `instrumentId`, as the document states it, to a bond from `hlx.products.fixed_rate_bond`. | `bondOption`, `repo`. |

`from_fpml` also takes `reporting_currency=` (a currency code for the book) and
`strict=True`, which raises `ValueError` at the first refusal and books
nothing.

Rules that hold for every element:

- The reporting party must be a party to the product. A `party` matching no
  party, or more than one, fails the whole document.
- A product facing more than one other party is refused.
- A trade holding more than one product element is refused.
- Without `counterparties`, every component discounts on its own currency's
  collateral. With it, a counterparty the master does not hold is refused.
- A trade books under the reporting party's `tradeId`, else the first the
  header states, else `label#position`. A trade whose identifier the book
  already holds is refused, not booked twice.
- A fee, premium or additional payment the reporting party pays or receives
  is booked beside the product as a `Fee` component, under a suffix such as
  `/fee/1` or `/premium/1`. An `otherPartyPayment` is read the same way.
- A date, number or code that does not parse, a missing required element, and
  a floating rate index the registry does not carry are each refused naming
  the element.

### Refusals

`refusals` is a `Records` with the columns `source`, `position`, `trade`,
`element` and `reason`. It holds one row per trade that was not booked, and
one row per document that could not be read at all. The good trades still
book. Report every refusal. Never present a partially imported book as the
whole portfolio: disclose the excluded trades before any total.

Before booking:

1. Identify the user's party from the document. Do not rely on the default of
   the first party unless the user is that party.
2. Compare trade identifiers and currencies against the confirmation.
3. Keep one refusal row per failed input.
4. Inspect the accepted book's market needs under the selected CSA.
5. Verify that the opposite party perspective reverses signed PV on the same
   market.

### A worked booking

```python
import datetime as dt
import helixio as hlx

# The quotes and the confirmation are illustrative and made up. Both parties,
# every identifier and every term are fictional.
US_LEI, THEIR_LEI = "HLXDEMO0000000000001", "EXCPTYBANK0000000002"
OUR_ID, THEIR_ID = "HDB-IRS-2026-0417", "ECB-77310"


def dates(period_id, months, centres):
    """Calculation and payment dates of one stream, rolling on the 16th."""
    unit = ("1", "Y") if months == 12 else (str(months), "M")
    frequency = f"<periodMultiplier>{unit[0]}</periodMultiplier><period>{unit[1]}</period>"
    return f"""
        <calculationPeriodDates id="{period_id}">
          <effectiveDate>
            <unadjustedDate>2026-12-16</unadjustedDate>
            <dateAdjustments><businessDayConvention>NONE</businessDayConvention></dateAdjustments>
          </effectiveDate>
          <terminationDate>
            <unadjustedDate>2030-12-16</unadjustedDate>
            <dateAdjustments>
              <businessDayConvention>MODFOLLOWING</businessDayConvention>{centres}
            </dateAdjustments>
          </terminationDate>
          <calculationPeriodDatesAdjustments>
            <businessDayConvention>MODFOLLOWING</businessDayConvention>{centres}
          </calculationPeriodDatesAdjustments>
          <calculationPeriodFrequency>{frequency}<rollConvention>16</rollConvention></calculationPeriodFrequency>
        </calculationPeriodDates>
        <paymentDates>
          <calculationPeriodDatesReference href="{period_id}" />
          <paymentFrequency>{frequency}</paymentFrequency>
          <payRelativeTo>CalculationPeriodEndDate</payRelativeTo>
          <paymentDatesAdjustments>
            <businessDayConvention>MODFOLLOWING</businessDayConvention>{centres}
          </paymentDatesAdjustments>
        </paymentDates>"""


TARGET = "<businessCenters><businessCenter>EUTA</businessCenter></businessCenters>"
NOTIONAL = """<notionalSchedule><notionalStepSchedule>
              <initialValue>18000000.00</initialValue><currency>EUR</currency>
            </notionalStepSchedule></notionalSchedule>"""

# A four-year EUR swap starting 16 December 2026. party1 pays EURIBOR 3M
# quarterly on ACT/360 and receives 2.55% fixed annually on 30E/360.
CONFIRMATION = f"""<?xml version="1.0" encoding="utf-8"?>
<dataDocument xmlns="http://www.fpml.org/FpML-5/confirmation" fpmlVersion="5-14">
  <trade>
    <tradeHeader>
      <partyTradeIdentifier>
        <partyReference href="party1" /><tradeId>{OUR_ID}</tradeId>
      </partyTradeIdentifier>
      <partyTradeIdentifier>
        <partyReference href="party2" /><tradeId>{THEIR_ID}</tradeId>
      </partyTradeIdentifier>
      <tradeDate>2026-11-02</tradeDate>
    </tradeHeader>
    <swap>
      <swapStream>
        <payerPartyReference href="party1" />
        <receiverPartyReference href="party2" />{dates("floatPeriods", 3, TARGET)}
        <resetDates id="floatResets">
          <calculationPeriodDatesReference href="floatPeriods" />
          <resetRelativeTo>CalculationPeriodStartDate</resetRelativeTo>
          <fixingDates>
            <periodMultiplier>-2</periodMultiplier><period>D</period><dayType>Business</dayType>
            <businessDayConvention>NONE</businessDayConvention>{TARGET}
            <dateRelativeTo href="floatResets" />
          </fixingDates>
          <resetFrequency><periodMultiplier>3</periodMultiplier><period>M</period></resetFrequency>
          <resetDatesAdjustments>
            <businessDayConvention>MODFOLLOWING</businessDayConvention>{TARGET}
          </resetDatesAdjustments>
        </resetDates>
        <calculationPeriodAmount>
          <calculation>
            {NOTIONAL}
            <floatingRateCalculation>
              <floatingRateIndex>EUR-EURIBOR-Reuters</floatingRateIndex>
              <indexTenor><periodMultiplier>3</periodMultiplier><period>M</period></indexTenor>
            </floatingRateCalculation>
            <dayCountFraction>ACT/360</dayCountFraction>
          </calculation>
        </calculationPeriodAmount>
      </swapStream>
      <swapStream>
        <payerPartyReference href="party2" />
        <receiverPartyReference href="party1" />{dates("fixedPeriods", 12, TARGET)}
        <calculationPeriodAmount>
          <calculation>
            {NOTIONAL}
            <fixedRateSchedule><initialValue>0.0255</initialValue></fixedRateSchedule>
            <dayCountFraction>30E/360</dayCountFraction>
          </calculation>
        </calculationPeriodAmount>
      </swapStream>
    </swap>
  </trade>
  <party id="party1">
    <partyId>{US_LEI}</partyId><partyName>Helixio Demo Bank</partyName>
  </party>
  <party id="party2">
    <partyId>{THEIR_LEI}</partyId><partyName>Example Counterparty Bank</partyName>
  </party>
</dataDocument>
"""
documents = [("hdb-irs-2026-0417.xml", CONFIRMATION)]

# Book it as each party. The trade id follows the party.
read = hlx.Book.from_fpml(documents, party=US_LEI)
ours, refusals = read.book, read.refusals
assert refusals.to_dict()["source"] == [], "every refusal is reported"
their_read = hlx.Book.from_fpml(documents, party=THEIR_LEI)
theirs, their_refusals = their_read.book, their_read.refusals
assert their_refusals.to_dict()["source"] == []
assert [t[0] for t in ours.trades()] == [OUR_ID]
assert [t[0] for t in theirs.trades()] == [THEIR_ID]

swap = ours.trades()[0][1]
assert swap.product() == hlx.products.ProductKind.VanillaSwap
assert dict(swap.market_data_needs())["discount"] == "EUR"

# A small EUR market. The swap starts after the valuation date, so it needs
# no fixings.
valuation = dt.date(2026, 11, 2)
eur_sheet = {
    "EUR-ESTR-OIS": {"1Y": 0.02412, "2Y": 0.02385, "3Y": 0.02403, "5Y": 0.02476,
                     "7Y": 0.02561, "10Y": 0.02688},
    "EUR-EURIBOR-3M-IRS": {"1Y": 0.02561, "2Y": 0.02538, "3Y": 0.02557, "5Y": 0.02634,
                           "7Y": 0.02722, "10Y": 0.02851},
}
market = hlx.MarketContext(valuation).with_recipe_quotes("EUR", eur_sheet)

our_pv = swap.npv(market)
their_pv = theirs.trades()[0][1].npv(market)
assert our_pv != 0.0
assert abs(our_pv + their_pv) < 1e-6, "opposite parties, opposite sign"
```

A counterparty master moves the discounting to the CSA, and a document that
cannot be read becomes one refusal row while the good one still books:

```python
master = [hlx.Counterparty(THEIR_LEI, "USD-SOFR")]
under_csa = hlx.Book.from_fpml(documents, party=US_LEI, counterparties=master).book
assert dict(under_csa.trades()[0][1].market_data_needs())["discount"] == "EUR-CSA-USD"

batch = [("truncated.xml", "<dataDocument"), *documents]
read = hlx.Book.from_fpml(batch, party=US_LEI)
book, refusals = read.book, read.refusals
rows = refusals.to_dict()
assert len(book.trades()) == 1 and rows["source"] == ["truncated.xml"]
print(rows["reason"][0])          # why it was not booked

trade = hlx.fpml.read_all(CONFIRMATION, party=THEIR_LEI)[0]
assert (trade.id(), trade.reporting_party(), trade.counterparty()) == (THEIR_ID, "party2", "party1")
```

## Elements

Sixteen product elements are accepted. Any other product element is refused
by name. Within an accepted element, a child element the mapper does not list
is refused by name as well, so the "Refused" lists below name the common
cases and are not exhaustive.

| Element | Read into | Caller supplies |
|---|---|---|
| `swap` | VanillaSwap, OvernightIndexedSwap, TenorBasisSwap, CrossCurrencySwap, ZeroCouponInflationSwap, YoyInflationSwap, CallableSwap | party |
| `swaption` | EuropeanSwaption, BermudanSwaption | party |
| `capFloor` | InterestRateCapFloor | party |
| `fra` | ForwardRateAgreement | party |
| `bulletPayment` | Fee | party |
| `termDeposit` | MoneyMarket | party |
| `fxSingleLeg` | FxForward | party |
| `fxSwap` | FxSwap | party |
| `fxOption` | FxOption | party |
| `strategy` | FxForward, FxSwap, FxOption, one per leg | party |
| `creditDefaultSwap` | CreditDefaultSwap, IndexCreditDefaultSwap | party, credit for a single name |
| `creditDefaultSwapOption` | CreditDefaultSwapOption | party, credit for a single name |
| `bondOption` | BondOption | party, securities |
| `repo` | Repo, OpenRepo | party, securities |
| `equityOption` | EquityOption | party |
| `returnSwap` | EquityTotalReturnSwap | party |

`counterparties` is optional for every row.

Floating rate indices resolve through closed tables. Term rates: EUR-EURIBOR,
JPY-TIBOR, SEK-STIBOR, ZAR-JIBAR and CNY-FR007, at a tenor the registry
carries. Overnight rates: USD-SOFR, USD-EFFR, EUR-ESTR, EUR-EONIA, GBP-SONIA,
JPY-TONA, CHF-SARON, BRL-CDI and CLP-ICP. Price indices: UK-RPI, US-CPI-U and
EUR-HICPXT. Any other index is refused as unknown.

### `swap`

**Read into.** VanillaSwap (fixed against a term rate), OvernightIndexedSwap
(fixed against an overnight rate), TenorBasisSwap (two floating streams in one
currency), CrossCurrencySwap (two currencies), ZeroCouponInflationSwap or
YoyInflationSwap (fixed against a price index). A swap with a
`cancelableProvision` reads into CallableSwap, the plain swap kept as its
underlying.

**Read.**

- Exactly two `swapStream` elements, one paid and one received.
- Effective and termination dates with their own adjustments, a first period
  start date, stated first and last regular period dates, a stub period type,
  day-of-month, `EOM`, `IMM` and `NONE` roll conventions, and a one-term
  period.
- Notional and fixed-rate step schedules. A `knownAmountSchedule` stream as
  dated amounts.
- A flat spread and a flat floating rate multiplier.
- Payment at the calculation period end, with a payment offset in days.
- A payment frequency that is a whole multiple of the calculation frequency
  on a term-rate stream, with `Flat`, `Straight` or `SpreadExclusive`
  compounding.
- Reset dates relative to the period start or end, with a fixing offset in
  business or calendar days.
- A floating initial or final stub on one other tenor, or interpolated between
  two.
- Overnight streams: `calculationParameters` with compounding or averaging,
  applicable business days, lookback, lockout, a standard observation shift,
  and daily observation cap and floor rates. Final rate rounding to nearest.
- Cross-currency: principal exchanges with a final exchange, an optional
  initial exchange, and an FX-linked notional as a resetting leg.
- Non-deliverable settlement through a `settlementProvision`, where the rate
  option is the one the pair's NDF template states.
- Inflation: lag in months, `Linear`, `LinearZeroYield` or `None`
  interpolation, and an initial index level on a zero-coupon swap.
- `earlyTerminationProvision`, mandatory or optional, settled in cash: the
  trade reads as the full swap.
- `cancelableProvision` with European or Bermudan exercise.
- Each `additionalPayment` as a fee.

**Refused.**

- A swap with other than two streams, both streams on the same side, or two
  fixed streams.
- `payRelativeTo` other than `CalculationPeriodEndDate`.
- A payment frequency that is not a whole multiple of the calculation
  frequency, a longer payment frequency on a fixed stream, or one on a
  floating stream without a `compoundingMethod`.
- A stated `firstPaymentDate` that is not the first generated payment.
- A reset frequency different from the calculation frequency. `resetDates` on
  a fixed stream.
- A stepped spread or stepped floating rate multiplier.
- An agreed `stubRate`, a stub with more than two floating rates, a stub on a
  compounding stream, and `stubCalculationPeriodAmount` on a fixed or
  overnight stream.
- `capRateSchedule` or `floorRateSchedule` on a swap stream.
- `compoundingMethod` on a fixed or inflation stream, and a compounding
  method that does not fit an overnight spread.
- Overnight: a calculation method other than compounding or averaging, an
  observation shift that is not `Standard` or that names additional business
  days, rounding other than nearest, `calculationParameters` on a term rate,
  and a bare overnight rate with no `calculationParameters`.
- Single-currency: `principalExchanges`, `fxLinkedNotionalSchedule`, a spread
  on both floating streams, and a `settlementProvision` on one stream only.
- Cross-currency: a stream without `principalExchanges`, or with no final
  exchange.
- Non-deliverable: a reference currency other than the stream's, a fixing on
  or after its payment, and a settlement rate option the pair's template does
  not state.
- Inflation: two inflation streams, streams in two currencies, an index tenor
  other than one year, a lag not in months, a stepped fixed rate, payments off
  the period end, zero-coupon streams on different dates, year-on-year streams
  on different periods, and `initialIndexLevel` on a year-on-year swap.
- `resetDates`, `stubCalculationPeriodAmount` or `principalExchanges` on a
  `knownAmountSchedule` stream.
- Early termination without `cashSettlement`. American exercise in any
  provision. A `cancelableProvision` on a swap that is not fixed against one
  floating rate, or whose fixed rate steps.

**Caller supplies.** Nothing beyond the reporting party.

### `swaption`

**Read into.** EuropeanSwaption or BermudanSwaption. The swap is kept as the
trade's underlying.

**Read.** The underlying `swap` as above, where it is fixed against a term or
overnight rate. European exercise with one expiry, Bermudan exercise dates,
stated as adjustable or relative dates. The strike is the swap's fixed rate.
Payer or receiver follows from the buyer and the fixed side. Cash settlement
on a European swaption under the par yield curve unadjusted method. A
`swaptionStraddle` as a payer and a receiver. Each `premium` as a fee. A sold
option books at quantity -1.

**Refused.**

- `americanExercise`.
- An underlying that is not a fixed-floating swap in one currency.
- A stepped fixed rate on the underlying.
- A European exercise with more than one expiry.
- A cash settlement method other than par yield curve unadjusted.
- `cashSettlement` under Bermudan exercise.

**Caller supplies.** Nothing beyond the reporting party.

### `capFloor`

**Read into.** InterestRateCapFloor. One strip per run of equal strike, so a
stepped strike schedule books several. A collar books its cap and its floor,
bought and sold as stated.

**Read.** One `capFloorStream`, read as a swap stream on a term rate. A
`capRateSchedule`, a `floorRateSchedule`, or both, each with its buyer. Each
`premium` and `additionalPayment` as a fee.

**Refused.**

- A stream with neither a cap nor a floor schedule.
- A stream without a floating rate, or on an overnight rate.
- A compounding stream.
- Everything a swap stream refuses.

**Caller supplies.** Nothing beyond the reporting party.

### `fra`

**Read into.** ForwardRateAgreement, on the buyer's side.

**Read.** Adjusted effective and termination dates, the fixing date offset,
day count, notional, fixed rate, and one index with one tenor.

**Refused.**

- `fraDiscounting` other than `ISDA`.
- More than one `indexTenor`.
- A fixing offset not in days.

**Caller supplies.** Nothing beyond the reporting party.

### `bulletPayment`

**Read into.** Fee: one dated amount, signed for the reporting party.

**Read.** The `payment`: payer, receiver, amount, currency, and its adjusted
date or its date rolled under its own adjustments.

**Refused.**

- A payment the reporting party neither pays nor receives.

**Caller supplies.** Nothing beyond the reporting party.

### `termDeposit`

**Read into.** MoneyMarket, a deposit. The payer lends and the receiver
borrows.

**Read.** Start and maturity dates, principal, fixed rate and day count. The
stated `interest` and `payment` amounts are what the terms imply and are not
read.

**Refused.**

- `features`, as on a dual-currency deposit.

**Caller supplies.** Nothing beyond the reporting party.

### `fxSingleLeg`

**Read into.** FxForward. A spot, a forward or a non-deliverable forward.

**Read.** The two exchanged currencies with their payers and receivers, the
value date, and the quote basis of the exchange rate. The base is the quoted
pair's first currency where the rate is quoted per unit of it. The rate is the
stated amounts' ratio. `nonDeliverableSettlement` with its settlement currency
and fixing date.

**Refused.**

- Both currencies received by the same party.
- A quote basis other than the two currency-per-currency forms.
- An exchange rate quoted on another pair.
- A non-deliverable pair with no NDF template.

**Caller supplies.** Nothing beyond the reporting party.

### `fxSwap`

**Read into.** FxSwap.

**Read.** `nearLeg` and `farLeg`, each read as an `fxSingleLeg`.

**Refused.**

- Any child other than the two legs and the product identifiers.
- Everything `fxSingleLeg` refuses, on either leg.

**Caller supplies.** Nothing beyond the reporting party.

### `fxOption`

**Read into.** FxOption. European or American vanilla. A sold option books at
quantity -1.

**Read.** Put and call currency amounts, the strike and its quote basis,
expiry and value dates, and each `premium` as a fee. The strike is read as
quote per base: a put on the put currency where it is quoted in call currency
per put currency, a call on the call currency otherwise. `cashSettlement` with
its settlement currency and fixing reads as a non-deliverable option. An
American option is exercisable from the valuation date and delivers on its
latest value date.

**Refused.**

- `features`, so a barrier or an Asian option.
- A `strikeQuoteBasis` other than the two currency-per-currency forms.
- A cash-settled pair with no NDF template.

**Caller supplies.** Nothing beyond the reporting party.

### `strategy`

**Read into.** One FxForward, FxSwap or FxOption per leg, each with its own
premiums. The first leg books under the trade identifier and later legs under
`/leg/2`, `/leg/3` and so on.

**Read.** Any number of `fxSingleLeg`, `fxSwap` and `fxOption` children.

**Refused.**

- Any other product inside the strategy.
- Everything the leg's own element refuses.

**Caller supplies.** Nothing beyond the reporting party.

### `creditDefaultSwap`

**Read into.** CreditDefaultSwap for one reference entity.
IndexCreditDefaultSwap for `indexReferenceInformation`.

**Read.** Protection buyer and seller, effective and scheduled termination
dates, calculation amount, the fixed rate, and a fixed recovery factor under
`cashSettlementTerms`. A single name on the standard quarterly schedule reads
as the standard contract. Another frequency, roll day or first payment date
builds the premium schedule from the stated dates. An index reads its family,
series and annex version: CDX NA IG, CDX NA HY, iTraxx Europe and iTraxx
Europe Crossover. An `initialPayment` is a fee on its stated date, else on the
standard cash settlement date.

**Refused.**

- `basketReferenceInformation` and `tranche`.
- A reference obligation that is a `loan` or a `mortgage`.
- A single name with no `credit` entry, unless the documentation states the
  2014 credit definitions and a standard North American or European corporate
  matrix term.
- An index name outside the four families, including sector and sub-indices.
- On an index, a premium frequency other than quarterly or a roll other than
  the 20th or `IMM`.
- A premium frequency not in months or years, or a roll day outside 1 to 30.

**Caller supplies.** `credit` for a single name: the entity's `entityId` or
`entityName` mapped to its identity. Without an entry, the fallback above
reads the entity as senior unsecured on the matrix term's clause. An index
needs nothing beyond the reporting party.

### `creditDefaultSwapOption`

**Read into.** CreditDefaultSwapOption, on a single name or an index.

**Read.** Buyer and seller, `optionType` (`Payer` or `Call`, `Receiver` or
`Put`), European expiry as an adjustable date, the strike as a spread or a
reference to one, and each `premium` as a fee. The underlying
`creditDefaultSwap` is read as above, its protection starting the day after
expiry at the earliest. A single-name option with a `knockOut` feature knocks
out on default; without one it carries front-end protection.

**Refused.**

- Any other `optionType`.
- Exercise other than European.
- Everything `creditDefaultSwap` refuses.

**Caller supplies.** `credit` for a single name, as for `creditDefaultSwap`.

### `bondOption`

**Read into.** BondOption, European, on the master's bond. The quantity is the
stated notional over the bond's face, negative where the reporting party
sells.

**Read.** `optionType` (`Call` or `Put`), the European expiry, the strike as a
clean price, a settlement date, the notional amount, and each `premium` as a
fee. The bond comes from `securities`, never from the terms the document
restates. A restated coupon may be a decimal or a percentage.

**Refused.**

- `americanExercise` and `bermudaExercise`.
- `convertibleBond`.
- A strike other than a price.
- A bond none of whose `instrumentId` values is in `securities`.
- A restated `couponRate` or `maturity` that disagrees with the master's bond.

**Caller supplies.** `securities`: the bond, keyed by an `instrumentId` the
document states.

### `repo`

**Read into.** Repo for a term repo. OpenRepo where the document states a
`callingParty` and no `farLeg`.

**Read.** The near leg's settlement date, cash amount and currency, and the
collateral's clean or dirty price. The far leg's settlement date. A fixed
rate, or an overnight index with a flat spread. Day count. Initial margin as a
margin ratio or a haircut. The reporting party lends cash where it buys the
collateral on the near leg.

**Refused.**

- A `callingParty` together with a `farLeg`.
- A `duration` that contradicts the legs.
- A floating rate on an index that is not overnight.
- Neither or both of a fixed and a floating rate.
- A collateral with neither a clean nor a dirty price.
- An initial margin with both a ratio and a haircut, or with neither.
- A haircut outside `[0, 1)` or a nonpositive margin ratio.
- An open repo in a currency with no general-collateral repo template.
- A bond missing from `securities`, or one whose restated terms disagree.

**Caller supplies.** `securities`: the collateral bond, keyed by an
`instrumentId` the document states.

### `equityOption`

**Read into.** EquityOption, European or American, on one share or index. The
size is the number of options times the entitlement, negative where the
reporting party sells.

**Read.** `optionType` (`Call` or `Put`), the underlyer's `instrumentId`, the
expiry, the strike price, the settlement currency or else the underlyer's, and
each `equityPremium` as a fee.

**Refused.**

- A basket underlyer.
- An underlyer other than a share or an index.
- `equityBermudaExercise`.
- `feature`, so a barrier, knock or Asian option.

**Caller supplies.** Nothing beyond the reporting party.

### `returnSwap`

**Read into.** EquityTotalReturnSwap: the total return on its shares against
its interest leg's funding.

**Read.** One `returnLeg` on a single underlyer or a basket of shares and
listed equity indices, each with its open units and initial net price. The
effective date, interim payment dates and final payment date as the reset
dates. One dividend payout ratio for the whole basket. An `interestLeg` in the
same currency: a term rate with a flat spread, an overnight rate with its
`calculationParameters`, or a fixed rate. Each `additionalPayment` as a fee.

**Refused.**

- More than one `returnLeg`, or none.
- `fxFeature` and `principalExchangeFeatures` on the return leg.
- An underlyer that is a bond, a convertible bond, a fund, or an index with no
  exchange.
- An underlyer without open units or an initial net price.
- Different dividend payout ratios in one basket.
- An interest leg in another currency, or with neither or both of a fixed and
  a floating rate.
- A lockout on an overnight interest leg.

**Caller supplies.** Nothing beyond the reporting party.

## Stated cashflows and writing results back

A swap stream may carry a `cashflows` block: the payments the document itself
states. The reader keeps them beside the instrument so the generated schedule
can be checked against them. Only `swap` and `swaption` carry them.

- `trade.stated_cashflows()` lists every stream's stated rows in document
  order. Each is a `hlx.fpml.StatedCashflow` with `stream` (one-based),
  `payment_date`, `accrual_start`, `accrual_end`, `notional` and
  `fixing_dates`. The list is empty where no stream states a block.
- `trade.cashflows_match_parameters()` is the document's own claim: `False`
  when any stream says its cashflows do not match its parameters, `True` when
  every stream that states the flag says they do, `None` where none states it.
- `trade.stream_instrument()` is the instrument whose legs the streams were
  read into: the underlying swap of a swaption or a cancelable swap, the
  product otherwise.
- `trade.leg_of_stream()` gives, for each stream in document order, the
  zero-based leg of that instrument. A swap orders its legs by role, not as
  the document orders its streams.

`trade` is a `hlx.fpml.FpmlTrade`. It also gives `instrument()`,
`underlying()`, `components()`, `id()`, `us()`, `counterparty()` and
`trade_date()`.

`hlx.fpml.complete(text, market)` prices the first trade of a document and
returns the document's text with values inserted into each stated row. Nothing
else in the text changes.

- Each stated row still owed gains its number of days, year fraction,
  forecast rate, forecast amount, discount factor and present value. Each rate
  observation gains its observed rate where the fixing has printed, its
  forecast rate otherwise.
- Each stated principal exchange still owed gains its discount factor and
  present value.
- A row or exchange already paid by the market's date is left as stated.
- A stream without a `cashflows` block is left alone. A document with none
  comes back unchanged.

It applies to a `swap`, or the `swap` inside a `swaption`, whose stated
streams hold fixed, term-rate or compounding term-rate coupons. It raises
`ValueError` for a stream with any other coupon kind (an overnight stream, for
one), a stream whose stated rows or exchanges differ in number from the
generated ones, a document that already carries a value it would write, a
document the reader refuses, and a market that cannot price the trade.

```python
trade = hlx.fpml.read(CONFIRMATION)                 # as party1, the first party
assert trade.stream_instrument().product() == hlx.products.ProductKind.VanillaSwap
assert trade.leg_of_stream() == [1, 0]              # stream 1 is the floating leg
assert trade.stated_cashflows() == []               # this document states none
assert trade.cashflows_match_parameters() is None
assert hlx.fpml.complete(CONFIRMATION, market) == CONFIRMATION
```

## What has no FpML route

A product not listed above cannot be booked from FpML. Build it from a
template or a product builder instead, as [products.md](products.md)
describes, and add it to the same book.
