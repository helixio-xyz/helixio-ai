# Worked desk requests

## Worked example: "Price 10k usd sofr 5y5y, calculate roll and carry for the next 3mths"

```python
import datetime as dt
import json
import helixio as hlx

valuation = dt.date(2026, 11, 20)

# Illustrative SOFR OIS mids, made up for this example: not market data.
sheet = {"USD-SOFR-OIS": {"1Y": 0.0372, "2Y": 0.0362, "3Y": 0.0361,
                          "5Y": 0.0368, "10Y": 0.0389, "30Y": 0.0405}}
market = hlx.MarketContext(valuation).with_recipe_quotes("USD", sheet)

# "usd sofr" is the template; "5y5y" a 5Y swap 5Y forward; assume receiver confirmed.
sofr = hlx.templates.get("USD-SOFR-OIS")
fwd = sofr.swap(valuation).with_maturity("5Y5Y").at_par(market)
par = fwd.par_rate(market)

# "10k" is DV01: the book solves the quantity.
book = hlx.Book(market=market).add("REC-5Y5Y", fwd, dv01=10_000)
dv01 = book.report([hlx.risk.rates.DV01]).where(measure="DV01").one("value")

# Carry and roll to three months on this market alone.
cr = book.carry_roll("3M")
print(f"5Y5Y mid {par:.4%}; DV01 {dv01:,.0f} per bp (receiver)")
print(cr.records())        # leg, value (USD), bp of DV01: cash, carry, roll, total
assert abs(abs(dv01) - 10_000) < 0.01
assert cr.amount("total") == cr.amount("cash") + cr.amount("carry") + cr.amount("roll")
```

What the four legs mean, and what to say about them:

- `cash`: what is paid between today and the horizon. A bond that trades
  ex-dividend (a SAGB, a gilt) also counts a coupon it has gone ex by the
  horizon, which its holder is still owed.
- `carry`: the value with **forwards realised** (today's curves read forward to
  the horizon) less today's. A forward starter at par carries about nothing.
- `roll`: the value on a **static curve** (today's quotes rebuilt at the
  horizon) less the forwards-realised value. This is "rolling down the curve".
- `total`: the three summed. `bp` is each leg over the book's DV01.

A bullet bond carries at **constant yield** instead: coupon income and pull to
par at today's yield, less funding at the market's repo curve, or at the
discount curve plus `repo_spread` (15bp by default) where none is held. Read
`cr.assumed()` and `cr.held()` and repeat them in the answer.

### Reading results

Every table is a `Records`. Narrow it before reading:

```python
report = book.report([hlx.risk.NPV, hlx.risk.rates.DV01])
report.columns                               # ['measure', 'label', 'value', 'scale', 'curve', 'date']
report.where(measure="DV01").one("value")    # one cell of a one-row table
cr.records().to_map("leg", "value")             # {'cash': ..., 'carry': ..., 'roll': ..., 'total': ...}
payload = json.dumps(report.to_records(), default=str)   # dates need a default
```

## Worked example: "price 5y vs 10y zaronia"

"5y vs 10y" is a curve spread: the 10Y par rate less the 5Y, in bp, on one
index. Both rates come from the library; the spread is only their difference.

```python
# Illustrative ZARONIA OIS mids, made up for this example: not market data.
zar_sheet = {"ZAR-ZARONIA-OIS": {"1Y": 0.0705, "2Y": 0.0690, "3Y": 0.0695,
                                 "5Y": 0.0720, "7Y": 0.0750, "10Y": 0.0790,
                                 "20Y": 0.0850}}
zar = hlx.MarketContext(valuation).with_recipe_quotes("ZAR", zar_sheet)
zaronia = hlx.templates.get("ZAR-ZARONIA-OIS")
pars = {t: zaronia.swap(valuation).with_maturity(t).at_par(zar).par_rate(zar) for t in ("5Y", "10Y")}
spread_bp = (pars["10Y"] - pars["5Y"]) * 1e4
print(f"ZARONIA 5Y {pars['5Y']:.4%}, 10Y {pars['10Y']:.4%}: 5s10s {spread_bp:+.1f}bp")
```

An example with confirmed per-leg DV01 ("10k 5s10s steepener") is two legs, each added with
`dv01=10_000`: receive the 5Y, pay the 10Y. A fly is 2 × belly less the wings.

## Worked example: "Create 10k SAGB 10Y vs 10y swap attached to a portfolio, calculate carry for the next 3 mth"

"Attached to a portfolio" is the in-session `Book`. "SAGB 10Y vs 10y swap" is
a long bond against a payer swap of the same tenor, each sized to 10k DV01. The
ZAR swap that SAGB spreads are quoted against is 3M JIBAR ("vs zaronia" would
be the OIS instead).

If the configured source provides benchmark bonds, resolve the current benchmark with
`market.bond("ZAR-GOVT-10Y").bond.instrument()`. A tenor the benchmark curve
does not hold that day is refused with the tenors it does hold: offer those and
ask. With no source, ask which SAGB, or book one from stated terms as below.

helixio's ZAR recipe builds ZARONIA alone; the JIBAR projection curve needs a
recipe of your own, stated as data and supplied as a source supplies one:

```python
# Illustrative ZARONIA and JIBAR mids, and R2037's terms from its prospectus,
# used here without a source: not market data.
jibar = hlx.templates.get("ZAR-JIBAR-3M-IRS")
zar_recipe = hlx.curves.RecipeSpec(
    "ZAR", "ZAR", [("swaps", "ZAR-ZARONIA-OIS")],
    {"ZARONIA": "telescoping", "JIBAR": "ZAR-JIBAR-3M-IRS"},
)

class StatedRecipes:
    def recipes(self, ask):
        return [zar_recipe]

swap_sheet = {**zar_sheet, "ZAR-JIBAR-3M-IRS": {"1Y": 0.0725, "2Y": 0.0712, "5Y": 0.0745,
                                                "10Y": 0.0815, "20Y": 0.0870}}
needs_jibar = hlx.Book([("probe", jibar.swap(valuation).with_maturity("10Y").with_fixed_rate(0.08).build(), 1.0)])
# First check that the core overnight market lacks the term projection.
probe = needs_jibar.trades()[0][1]
try:
    probe.npv(zar)
except hlx.MissingMarketInputError as error:
    assert "projection(ZAR-JIBAR-3M)" in str(error)
else:
    raise AssertionError("Check whether core ZAR recipe coverage has changed")
zar_market = (hlx.MarketContext(valuation)
              .with_recipes_from(needs_jibar, StatedRecipes())
              .with_recipe_quotes("ZAR", swap_sheet))

assert ("projection", "ZAR-JIBAR-3M") in zar_market.contents()
print("Synthetic ZAR PV after adding JIBAR", probe.npv(zar_market))

r2037 = hlx.products.fixed_rate_bond("ZAR", dt.date(2013, 1, 31), dt.date(2037, 1, 31),
                                     coupon=0.085, frequency=hlx.dates.Frequency.SemiAnnual, day_count=hlx.dates.DayCountFraction.Act365Fixed)
pay_10y = jibar.swap(valuation).with_maturity("10Y").with_side(hlx.products.Side.Payer).at_par(zar_market)

package = (hlx.Book(market=zar_market)
           .add("SAGB-10Y", r2037.instrument(), dv01=10_000)
           .add("PAY-10Y", pay_10y, dv01=10_000))
carry = package.carry_roll("3M")
print(package.carry_roll_by_trade("3M"))    # each leg's cash, carry, roll, total, in ZAR and bp
print(carry.records())                         # the package: bp is empty, its DV01 nets to nothing
print("assumed:", carry.assumed())          # ['repo(ZAR) = discount(ZAR) + 15bp flat']
assert carry.bp(hlx.risk.CarryRollLeg.Total) is None
```

Say in the answer: the bond and swap each at 10k DV01, the package's carry in
ZAR, the repo assumption (`assumed()`), and that the quotes were illustrative.
