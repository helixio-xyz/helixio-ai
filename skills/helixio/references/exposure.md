# Counterparty exposure, collateral and wrong-way risk

Use a separate calculation for each netting set. The examples run in order
on synthetic, deterministic paths. All amounts are in one reporting currency.
Supply signed, undiscounted values from the holder's perspective. Sum trades
within each path and date before computing positive and negative parts.

| Input already available | Start with |
|---|---|
| Residual values after collateral | `hlx.ExposureProfile` |
| Values before cash margin | `hlx.MarginAgreement.profile` |
| One security per path | `collateral_profile` |
| Several eligible assets per path | `basket_profile` |
| Conditional survival curves aligned to those paths | `wrong_way_adjustments` on the resulting profile |

Use the matching schedule method to audit an individual path. Applying
margin to already collateralized values would count the same protection twice.

## 1. Check path weights and exposure signs

Rows are scenarios and columns are increasing positive year fractions.
The first scenario has probability 75%. At six months the second scenario
contributes 0.25 × 100 to expected positive exposure. Negative exposure
is reported as a positive magnitude. PFE is a weighted quantile of the
positive part, including zeros.

```python
from math import isclose
import helixio as hlx

times = [0.5, 1.0]
paths = [[-40, 60], [100, -20]]
profile = hlx.ExposureProfile(times, paths, weights=[3, 1], quantile=0.95)
table = profile.records().to_dict()
assert table["ee"] == [25, 45]
assert table["ene"] == [30, 5]
assert table["pfe"] == [100, 60]
```

## 2. Reconcile a unilateral loss

Hold own survival at one and funding spreads at zero to isolate CVA.
The counterparty default probabilities over the two intervals are 3%
and 7%. At 40% recovery the loss fraction is 60%. Use interval-end
discount factors and exposures. In the bilateral case the engine accounts
for which party defaults first.

```python
xva = profile.adjustments(
    [0.99, 0.98], [0.97, 0.90], [1, 1], [0, 0],
    counterparty_recovery=0.4, own_recovery=0.4,
)
expected = 0.6 * (0.99 * 25 * 0.03 + 0.98 * 45 * 0.07)
assert isclose(xva["cva"], expected)
assert xva["dva"] == xva["fva"] == 0
assert isclose(xva["net"], -expected)
```

Add the signed net adjustment to clean value once. Funding spreads are
annual decimals. The model charges funding on positive exposure only.

## 3. Separate settlement from closeout

Here each call settles one observation later. The closeout calculation
uses the settled position from one further observation back. A move from
60 to −10 requires a signed call of −70. On that date 60 has settled,
but only 40 is available at closeout. The residual is −10 − 40 = −50.

```python
lagged = hlx.MarginAgreement(settlement_lag=1, margin_period=1)
cash_rows = lagged.schedule([40, 60, -10, 0]).to_dict()
assert cash_rows["call"] == [40, 20, -70, 10]
assert cash_rows["balance"] == [0, 40, 60, -10]
assert cash_rows["closeout_collateral"] == [0, 0, 40, 60]
assert cash_rows["net"] == [40, 60, -50, -60]
```

Timing parameters count grid observations. On irregular dates the elapsed
time between calls can vary. For a security, supply prices and haircuts
at time zero and every observation. Rates have one value per interval.

## 4. Stress a security and keep the survival paths aligned

Both paths start with a call for 90. A price of 100 and a 10% haircut
give one unit. At the second date the stressed security is worth 80
with a 25% haircut. The frozen unit covers 60, leaving 30 exposed.
The other path still covers 90. Equal weights give expected exposure 15.

```python
agreement = hlx.MarginAgreement(margin_period=1)
assets = [
    hlx.CollateralPath([100, 100, 80], haircuts=[0, 0.10, 0.25]),
    hlx.CollateralPath([100, 100, 100], haircuts=[0, 0.10, 0.10]),
]
values = [[90, 90], [90, 90]]
ledger = agreement.collateral_schedule(times, values[0], assets[0]).to_dict()
assert ledger["call_units"] == [1, 0.5]
assert ledger["net"] == [90, 30]
secured = agreement.collateral_profile(times, values, assets)
assert secured.records().to_dict()["ee"] == [90, 15]
```

Place the entire 20% conditional default probability on the stressed
path in the second interval. The matched independent calculation uses
a 10% marginal default probability. With unit discounts, conditional
CVA is 0.5 × 30 × 0.20 × 0.6 = 1.8. Independent CVA is 0.9.

```python
risk = secured.wrong_way_adjustments(
    [1, 1], [[1, 0.8], [1, 1]], [1, 1], [0, 0],
    counterparty_recovery=0.4, own_recovery=0.4,
)
assert risk.marginal_survival == [1, 0.9]
assert isclose(risk.conditional["cva"], 1.8)
assert isclose(risk.independent["cva"], 0.9)
assert isclose(risk.cva_change, 0.9)
```

Keep the same row order for values, assets, scenario weights and survival
curves. Sorting any one input separately changes the dependence.

## 5. Decide whether a substitution pays for itself

An existing 100 balance starts in asset A. B saves 0.5 per year after
the first observation. Returning A and receiving B each cost 0.3.
With a one-year horizon keep A. With two years the saving is 1.0 and
the allocator switches. The opening balance itself incurs no fee.

```python
unit = hlx.CollateralPath([1, 1])
a = hlx.CollateralAsset("A", unit, [0, 0.015], lot_size=10, switching_fee=0.003)
b = hlx.CollateralAsset("B", unit, [0.01, 0.01], switching_fee=0.003)
opening = hlx.MarginAgreement(initial_balance=100)

def allocate(years):
    basket = hlx.CollateralBasket([a, b], holding_years=years)
    return opening.basket_schedule([1], [100], basket).to_dict()

short = allocate(1)
long = allocate(2)
assert short["call_units"] == [0, 0]
assert long["call_units"] == [-100, 100]
assert isclose(sum(long["switching_cost"]), 0.6)
assert long["portfolio_net"] == [0, 0]
```

Read one `portfolio_net` per time because it repeats on each asset row.
Sum `switching_cost` across assets. It is charged on gross transfers at
call time. `annual_cost` measures settled carry. Pending calls count
toward committed units, so settlement does not trigger a second fee.

Asset and group limits are fractions of the eligible target. Inventory
and lot size are physical units. Keep a fractional asset for remainders.
Whole lots require zero unit remuneration. If the target is infeasible
or the search exceeds 100,000 nodes, inspect the target, haircuts, lot
values and caps. Setting `substitute=False` prioritizes retaining feasible
holdings. The holding horizon controls each decision independently.

For a complete two-path example, run `python -m collateral.basket_stress`
from `examples/python` in a matching checkout. The example combines
whole lots, a haircut shock and a one-step freeze, then reconciles the
additional CVA to USD 0.60.
