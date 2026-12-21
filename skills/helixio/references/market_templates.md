# Market templates

A market template is a named, runnable `MarketContext` on synthetic quotes. A
base builds curves from a quote sheet. A layer takes a market and returns it
with one class of input added. Every [product card](products.md) names the
composition that values it, such as `USD-OIS + RATE-VOLS`.

Every quote, fixing, level, volatility and identifier on this page is
illustrative and made up: not market data. Replace the values with a real
close or a [data source](markets.md#a-data-source) and keep the shape.

The blocks run in order in one session. A base needs only the first block. A
layer needs the first block and whichever base it is applied to.

| Name | Kind | Adds | Applies to |
|---|---|---|---|
| `USD-OIS` | base | `discount(USD)`, `projection(USD-SOFR)` | |
| `EUR-DUAL` | base | `discount(EUR)`, `projection(EUR-ESTR)`, `projection(EUR-EURIBOR-3M)`, `projection(EUR-EURIBOR-6M)` | |
| `ZAR-OIS` | base | `discount(ZAR)`, `projection(ZAR-ZARONIA)`, `projection(ZAR-JIBAR-3M)` | |
| `RATE-VOLS` | layer | swaption and cap/floor vols per held currency | any base |
| `HULL-WHITE` | layer | Hull-White mean reversion and sigma per held currency | any base |
| `FX` | layer | the other of USD and EUR, EUR/USD spot, `discount(EUR-CSA-USD)`, EUR/USD vols | `USD-OIS`, `EUR-DUAL` |
| `CREDIT` | layer | single-name and index survival curves, recoveries, credit vols, base and basket correlation | any base |
| `INFLATION` | layer | US CPI fixings, index curve, zero-coupon and year-on-year vols | `USD-OIS` |
| `BOND-REPO` | layer | repo curve and bond yield vols per held currency, a listed future price and its option vols | any base |
| `EQUITY` | layer | two equity spots and one vol surface | `USD-OIS` |

## Setup

```python
import datetime as dt
import helixio as hlx

valuation = dt.date(2026, 11, 2)


def currencies(market):
    """The currencies a market holds a plain discount curve for."""
    return sorted(key for kind, key in market.contents() if kind == "discount" and len(key) == 3)
```

## Bases

### `USD-OIS`

Recipe key `USD`. The sheet quotes `USD-SOFR-OIS` par swaps by tenor. One
solve gives the USD discount curve and the SOFR projection.

```python
USD_SHEET = {"USD-SOFR-OIS": {"1M": 0.0395, "3M": 0.0392, "6M": 0.0387, "1Y": 0.0381, "2Y": 0.0375,
                              "3Y": 0.0373, "5Y": 0.0377, "7Y": 0.0384, "10Y": 0.0395,
                              "15Y": 0.0408, "20Y": 0.0414, "30Y": 0.0405}}


def usd_ois():
    return hlx.MarketContext(valuation).with_recipe_quotes("USD", USD_SHEET)


assert usd_ois().contents() == [("discount", "USD"), ("projection", "USD-SOFR")]
```

### `EUR-DUAL`

Recipe key `EUR`. The sheet quotes `EUR-ESTR-OIS` for the discount curve and
`EUR-EURIBOR-3M-IRS` for the 3M projection. The core recipe builds no 6M
curve, so the 6M projection is calibrated by hand from `EUR-EURIBOR-6M-IRS`
quotes against the solved discount curve and pinned.

```python
EUR_SHEET = {"EUR-ESTR-OIS": {"1Y": 0.0241, "2Y": 0.0239, "3Y": 0.0240, "5Y": 0.0248, "7Y": 0.0256,
                              "10Y": 0.0269, "15Y": 0.0280, "20Y": 0.0284, "30Y": 0.0278},
             "EUR-EURIBOR-3M-IRS": {"1Y": 0.0256, "2Y": 0.0254, "3Y": 0.0256, "5Y": 0.0263, "7Y": 0.0272,
                                    "10Y": 0.0285, "15Y": 0.0297, "20Y": 0.0300, "30Y": 0.0293}}
EUR_6M_SHEET = {"1Y": 0.0264, "2Y": 0.0263, "3Y": 0.0265, "5Y": 0.0273, "7Y": 0.0282, "10Y": 0.0296}


def eur_dual():
    market = hlx.MarketContext(valuation).with_recipe_quotes("EUR", EUR_SHEET)
    calibration_instruments = hlx.calibration.par_calibration_instruments("EUR-EURIBOR-6M-IRS", valuation, EUR_6M_SHEET)
    six_month = hlx.calibration.curve(valuation, calibration_instruments, discount=market.curve("discount(EUR)")).curve()
    return market.with_projection("EUR-EURIBOR-6M", six_month)


assert ("projection", "EUR-EURIBOR-6M") in eur_dual().contents()
```

### `ZAR-OIS`

Recipe key `ZAR`, restated. The core ZAR recipe builds ZARONIA alone. This
base states a recipe that adds a JIBAR 3M projection from `ZAR-JIBAR-3M-IRS`
quotes and supplies it as a data source supplies its own. Use the same
pattern for any term index no shipped recipe builds.

```python
ZAR_SHEET = {"ZAR-ZARONIA-OIS": {"1Y": 0.0705, "2Y": 0.0690, "3Y": 0.0695, "5Y": 0.0720, "7Y": 0.0750,
                                 "10Y": 0.0790, "20Y": 0.0850},
             "ZAR-JIBAR-3M-IRS": {"1Y": 0.0725, "2Y": 0.0712, "5Y": 0.0745, "10Y": 0.0815, "20Y": 0.0870}}


class StatedRecipes:
    def recipes(self, ask):
        return [hlx.curves.RecipeSpec("ZAR", "ZAR", [("swaps", "ZAR-ZARONIA-OIS")],
                                      {"ZARONIA": "telescoping", "JIBAR": "ZAR-JIBAR-3M-IRS"})]


def zar_ois():
    jibar = hlx.templates.get("ZAR-JIBAR-3M-IRS")
    probe = jibar.swap(valuation).with_maturity("10Y").with_fixed_rate(0.08).build()
    return (hlx.MarketContext(valuation)
            .with_recipes_from(hlx.Book([("probe", probe, 1.0)]), StatedRecipes())
            .with_recipe_quotes("ZAR", ZAR_SHEET))


assert ("projection", "ZAR-JIBAR-3M") in zar_ois().contents()
```

## Layers

### `RATE-VOLS`

Normal swaption vols on an expiry by tenor grid and normal cap/floor vols on
the quarterly index tenor, for each currency the market holds. Expiries and
tenors are in years and vols are annual decimals.

```python
def rate_vols(market):
    expiries, tenors = [0.5, 1.0, 2.0, 5.0, 10.0], [1.0, 2.0, 5.0, 10.0, 30.0]
    swaption = [[0.0100, 0.0102, 0.0098, 0.0093, 0.0085],
                [0.0104, 0.0106, 0.0101, 0.0095, 0.0087],
                [0.0106, 0.0108, 0.0103, 0.0097, 0.0088],
                [0.0102, 0.0104, 0.0100, 0.0094, 0.0086],
                [0.0096, 0.0098, 0.0094, 0.0089, 0.0082]]
    caps = [[0.0098], [0.0104], [0.0109], [0.0112], [0.0106]]
    for ccy in currencies(market):
        market = (market
                  .with_swaption_vols(ccy, hlx.vols.RateVolSurface(expiries, tenors, swaption, "normal"))
                  .with_cap_vols(ccy, hlx.vols.RateVolSurface(expiries, [0.25], caps, "normal")))
    return market


assert ("swaption_vol", "USD") in rate_vols(usd_ois()).contents()
```

### `HULL-WHITE`

Two model parameters per held currency: mean reversion and sigma. Bermudan
and callable structures read them. Calibrate real ones with
`hlx.calibration.hull_white`.

```python
def hull_white(market):
    for ccy in currencies(market):
        market = market.with_hull_white(ccy, 0.03, 0.0095)
    return market


assert ("watched", "HW-USD-SIGMA") in hull_white(usd_ois()).contents()
```

### `FX`

Adds whichever of the USD and EUR curves the base lacks, the EUR/USD spot,
the EUR curve under USD collateral from recipe key `EUR-CSA-USD` quoted by
`EUR-USD-ESTR-SOFR-BASIS`, and an EUR/USD vol surface. A smile is
`(expiry, ATM, 25-delta risk reversal, 25-delta butterfly)`.

```python
def fx(market):
    held = currencies(market)
    if "USD" not in held:
        market = market.with_recipe_quotes("USD", USD_SHEET)
    if "EUR" not in held:
        market = market.with_recipe_quotes("EUR", EUR_SHEET)
    basis = {"EUR-USD-ESTR-SOFR-BASIS": {"1Y": -0.0009, "2Y": -0.0011, "3Y": -0.0012, "5Y": -0.0014,
                                         "7Y": -0.0015, "10Y": -0.0015}}
    smiles = [(dt.date(2027, 2, 2), 0.0720, -0.0055, 0.0019),
              (dt.date(2027, 11, 2), 0.0745, -0.0060, 0.0022),
              (dt.date(2028, 11, 2), 0.0760, -0.0062, 0.0024)]
    return (market
            .with_fx_rates([("EUR", "USD", 1.1437)])
            .with_recipe_quotes("EUR-CSA-USD", basis)
            .with_fx_vols(hlx.vols.FxVolSurface("EUR", "USD", valuation, smiles)))


assert ("discount", "EUR-CSA-USD") in fx(usd_ois()).contents()
```

### `CREDIT`

Flat-hazard survival curves with a 40% recovery for four USD names, one EUR
name and the on-the-run index series, plus credit vols for one name, a base
correlation skew for the index and one basket correlation. A credit key is
`ENTITY/SENIORITY/DOCCLAUSE/CCY`. Build a real curve from par spreads with
`hlx.calibration.survival`.

```python
CREDIT_NAMES = {"NORTHWIND": 0.018, "ORIOLE": 0.018, "PELICAN": 0.014, "QUILLON": 0.011}


def credit(market):
    flat = hlx.curves.SurvivalCurve.flat_hazard
    for name, hazard in CREDIT_NAMES.items():
        market = market.with_credit_curve(f"{name}/SeniorUnSec/XR14/USD", flat(valuation, hazard), recovery=0.40)
    market = market.with_credit_curve("EXAMPLECO/SeniorUnSec/MM14/EUR", flat(valuation, 0.024), recovery=0.40)
    series = hlx.credit.on_the_run("CDX.NA.IG", valuation)
    index = f"CDX.NA.IG.{series}v1"
    skew = hlx.curves.BaseCorrelation([(0.03, 0.32), (0.07, 0.41), (0.15, 0.52), (1.00, 0.70)])
    vols = hlx.vols.CreditVolSurface([(0.25, 0.52), (0.5, 0.48), (1.0, 0.44)])
    return (market
            .with_credit_curve(index, flat(valuation, 0.0095), recovery=0.40)
            .with_base_correlation(index, skew)
            .with_basket_correlation("BIRDS", 0.30)
            .with_credit_vols("NORTHWIND/SeniorUnSec/XR14/USD", vols))


assert credit(usd_ois()).has("credit", "NORTHWIND/SeniorUnSec/XR14/USD")
```

### `INFLATION`

Monthly `US-CPI-U` levels to September 2026 as fixings, a curve of forward
index levels after them, and normal zero-coupon and year-on-year vols on an
expiry by strike grid. A level is dated the first of the month it measures.

```python
def inflation(market):
    prints, level, month = [], 324.0, dt.date(2025, 7, 1)
    while month <= dt.date(2026, 9, 1):
        prints.append(("US-CPI-U", month, level))
        level += 0.75
        month = dt.date(month.year + month.month // 12, month.month % 12 + 1, 1)
    forwards = [(dt.date(2026, 9, 1), 334.5), (dt.date(2027, 9, 1), 345.9), (dt.date(2028, 9, 1), 354.4),
                (dt.date(2030, 9, 1), 371.75), (dt.date(2033, 9, 1), 398.6), (dt.date(2036, 9, 1), 427.3)]
    expiries, strikes = [1.0, 2.0, 5.0, 7.0, 10.0], [0.0, 0.02, 0.03, 0.04]
    cpi = [[0.0092, 0.0088, 0.0090, 0.0095], [0.0098, 0.0094, 0.0096, 0.0101],
           [0.0110, 0.0105, 0.0107, 0.0113], [0.0116, 0.0111, 0.0113, 0.0119],
           [0.0121, 0.0116, 0.0118, 0.0124]]
    yoy = [[0.0078, 0.0071, 0.0073, 0.0079], [0.0082, 0.0075, 0.0077, 0.0083],
           [0.0088, 0.0081, 0.0083, 0.0089], [0.0090, 0.0083, 0.0085, 0.0091],
           [0.0092, 0.0085, 0.0087, 0.0093]]
    return (market
            .with_fixings(prints)
            .with_inflation_curve("US-CPI-U", hlx.curves.InflationCurve(valuation, forwards))
            .with_cpi_vols("US-CPI-U", hlx.vols.CpiVolSurface(expiries, strikes, cpi, "normal"))
            .with_yoy_vols("US-CPI-U", hlx.vols.YoyVolSurface(expiries, strikes, yoy, "normal")))


assert ("inflation", "US-CPI-U") in inflation(usd_ois()).contents()
```

### `BOND-REPO`

For each held currency, a general collateral repo curve keyed by the currency
code as a flat spread to its discount curve, and lognormal bond yield vols.
Also the quoted price of one listed note future and a flat vol for options on
it. Pin a bond's own spread with `with_security_spread` and a special repo
rate with a second `with_repo_spread` under the bond's key.

```python
def bond_repo(market):
    yields = hlx.vols.RateVolSurface([0.25, 0.5, 1.0, 2.0], [2.0, 5.0, 10.0],
                                     [[0.235, 0.215, 0.205], [0.230, 0.212, 0.202],
                                      [0.224, 0.208, 0.199], [0.218, 0.204, 0.196]], "lognormal")
    for ccy in currencies(market):
        spread = hlx.curves.RepoSpreadCurve(valuation, [(dt.date(2027, 11, 2), -0.0012)])
        market = market.with_repo_spread(ccy, spread, f"discount({ccy})").with_bond_yield_vols(ccy, yields)
    return (market
            .with_future_price("CBOT-ZN-2027-03", 112.40)
            .with_future_option_vols("CBOT-ZN-2027-03", hlx.vols.FutureOptionVolSurface.flat(valuation, 0.055)))


assert ("repo", "USD") in bond_repo(usd_ois()).contents()
```

### `EQUITY`

Spots for two made-up tickers and a lognormal vol surface by expiry and
strike for the first. Dividends are fixings under `DIV-<ticker>`.

```python
def equity(market):
    expiries = [dt.date(2027, 2, 19), dt.date(2027, 11, 19), dt.date(2029, 11, 16)]
    strikes = [70.0, 80.0, 90.0, 100.0]
    vols = [[0.340, 0.300, 0.270, 0.255], [0.325, 0.290, 0.265, 0.250], [0.310, 0.280, 0.260, 0.248]]
    surface = hlx.vols.FutureOptionVolSurface(valuation, expiries, strikes, vols, "lognormal")
    return (market
            .with_equity_spot("NWND", 84.50)
            .with_equity_vols("NWND", surface)
            .with_equity_spot("HLCN", 212.00))


assert ("equity_spot", "NWND") in equity(usd_ois()).contents()
```

## Composing

A card's `Market template` line is a base followed by its layers, joined by
`+` and applied left to right.

```python
BASES = {"USD-OIS": usd_ois, "EUR-DUAL": eur_dual, "ZAR-OIS": zar_ois}
LAYERS = {"RATE-VOLS": rate_vols, "HULL-WHITE": hull_white, "FX": fx, "CREDIT": credit,
          "INFLATION": inflation, "BOND-REPO": bond_repo, "EQUITY": equity}


def compose(name):
    """The market a template line such as "USD-OIS + RATE-VOLS" names."""
    base, *layers = [part.strip() for part in name.split("+")]
    build = BASES[base]
    market = build()
    for layer in layers:
        add = LAYERS[layer]
        market = add(market)
    return market


market = compose("USD-OIS + RATE-VOLS")
underlying = (hlx.templates.get("USD-SOFR-OIS").swap(valuation)
              .with_maturity("1Y5Y").with_notional(30e6).with_fixed_rate(0.0390).with_side("payer").build())
option = hlx.products.european_swaption(underlying, dt.date(2027, 11, 2), strike=0.0390, side="payer")
print(option.market_data_needs())     # what the trade declares
print(f"{option.npv(market):,.2f} USD on illustrative quotes")
```

## Checking a market against a trade

`instrument.market_data_needs()` lists what a trade declares and
`market.contents()` what a market holds. A valuation on a market that lacks
an input raises `hlx.MissingMarketInputError` naming the kind and key. Add
the layer that supplies it, or bind the one input with its `with_*` binder
from [the binder table](markets.md#other-inputs).

```python
try:
    option.npv(usd_ois())
except hlx.MissingMarketInputError as error:
    print("missing:", error.kind, error.key)
else:
    raise AssertionError("a swaption needs swaption vols")
```

A seasoned trade also needs the fixings it has accrued. The templates hold
none for rates, so a trade that started before the valuation date needs
`with_fixings` on top.
