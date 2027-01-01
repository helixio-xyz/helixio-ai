"""Refresh the offline lookup pages against a built binding and its examples."""

import ast
import datetime as dt
import inspect
import os
import re
from pathlib import Path

import helixio as hlx

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "skills/helixio/references"
EXAMPLES = Path(os.environ.get("HELIXIO_EXAMPLES", ROOT.parent / "helixio/examples/python"))


def api():
    lines = [
        """# Public Python API

Use these headings to locate an owner, then ask for help on that object
or a member. Prefix each heading with the package alias and a dot. For the
package row itself use the alias alone. The installed signature and its
defaults take precedence when versions differ.

```python
import helixio as hlx

print(hlx.MarketContext.recipes.__doc__)
```
"""
    ]
    modules = [("", hlx)]
    for prefix, module in modules:
        for n in module.__all__:
            child = getattr(module, n)
            if inspect.ismodule(child) and hasattr(child, "__all__"):
                modules.append((f"{prefix}.{n}" if prefix else n, child))
        lines.extend(
            [
                f"## {prefix or 'Package'}",
                "",
                ", ".join(f"`{n}`" for n in sorted(module.__all__)),
                "",
            ]
        )
        for name in sorted(module.__all__):
            cls = getattr(module, name)
            if not inspect.isclass(cls):
                continue
            members = sorted(n for n in vars(cls) if not n.startswith("_"))
            if members:
                owner = f"{prefix}.{name}" if prefix else name
                lines.extend([f"### {owner}", "", ", ".join(f"`{n}`" for n in members), ""])
    return "\n".join(lines)


def examples():
    lines = [
        f"""# Worked examples for Helixio {hlx.__version__}

Use a matching checkout of https://github.com/helixio-xyz/helixio at
v{hlx.__version__} when available. Each entry is relative to examples/python
without the .py extension. Run from that directory with the shared synthetic
market package present. For example, run `python -m rates.interest_rate_swap`.
The Rust companion lives in examples/rust/examples under the same group.
Without a checkout use the installed skill's worked examples and help.

```python
import helixio as hlx

print(hlx.__version__)
```
"""
    ]
    root = EXAMPLES
    group = None
    for path in sorted(root.glob("*/*.py")):
        if path.name == "__init__.py":
            continue
        if group != path.parent.name:
            group = path.parent.name
            lines.extend(["", f"## {group}", ""])
        doc = ast.get_docstring(ast.parse(path.read_text(encoding="utf-8")))
        lines.append(f"- `{group}/{path.stem}` {doc.splitlines()[0]}")
    return "\n".join(lines) + "\n"


def recipes():
    rows = hlx.MarketContext("2026-11-02").recipes().to_rows()
    lines = [
        """# Core recipes

This snapshot uses a bare market at the synthetic example date. Query again
for the requested valuation date and compare with source-specific recipes.
A key groups curves. The role selects the segment of the curve and its
template tells you which conventions to use. Inspect each window before
combining policy meetings, futures and swaps. A blank window leaves the
segment unrestricted by this column.

```python
import helixio as hlx

catalog = hlx.MarketContext("2026-11-02").recipes().to_dict()
keys = sorted(set(catalog["key"]))
assert "USD" in keys and "ZAR" in keys
print(keys)
```

| Key | Curve | Role | Template | Window |
|---|---|---|---|---|"""
    ]
    for row in sorted(rows):
        lines.append("| " + " | ".join(map(str, row)) + " |")
    return "\n".join(lines) + "\n"


#: One representative construction per registered product, on synthetic terms:
#: product name -> (family file, market template, code that binds `trade`).
#: A card's generated lines are read off this instrument, so a product the
#: library registers and this table lacks stops the render by name. The market
#: template is a composition `references/market_templates.md` defines.
REPRESENTATIVE = {}


def _card(name, family, template, code):
    REPRESENTATIVE[name] = (family, template, code.strip("\n"))


_card(
    "VanillaSwap",
    "rates",
    "EUR-DUAL",
    """
trade = (hlx.templates.get("EUR-EURIBOR-3M-IRS").swap(valuation)
         .with_maturity("5Y").with_notional(50e6).with_fixed_rate(0.0265).with_side("payer").build())
""",
)

_card(
    "OvernightIndexedSwap",
    "rates",
    "USD-OIS",
    """
trade = (hlx.templates.get("USD-SOFR-OIS").swap(valuation)
         .with_maturity("5Y").with_notional(40e6).with_fixed_rate(0.0375).with_side("payer").build())
""",
)

_card(
    "ForwardRateAgreement",
    "rates",
    "EUR-DUAL",
    """
trade = hlx.templates.get("EUR-EURIBOR-3M-FRA").forward_rate_agreement(
    valuation, "3M", notional=25e6, struck_rate=0.0240, side="payer")
""",
)

_card(
    "RateFuture",
    "rates",
    "USD-OIS",
    """
trade = hlx.templates.get("USD-SOFR-3M-FUT").rate_future_contract(2027, 9, contracts=10.0, traded_price=96.30)
""",
)

_card(
    "ZeroCouponSwap",
    "rates",
    "EUR-DUAL",
    """
trade = hlx.templates.get("EUR-EURIBOR-3M-ZCS").zero_coupon_swap(
    valuation, "7Y", notional=25e6, fixed_rate=0.0265, side="payer")
""",
)

_card(
    "TenorBasisSwap",
    "rates",
    "EUR-DUAL",
    """
trade = hlx.templates.get("EUR-ESTR-EURIBOR-BASIS").tenor_basis_swap(
    dt.date(2026, 11, 4), dt.date(2031, 11, 4), notional=60e6, spread=0.0015)
""",
)

_card(
    "CrossCurrencySwap",
    "rates",
    "USD-OIS + FX",
    """
trade = hlx.templates.get("EUR-USD-ESTR-SOFR-BASIS").cross_currency_swap(
    dt.date(2026, 11, 4), dt.date(2031, 11, 4), notional=40e6, fx_rate=1.1437, spread=-0.0014)
""",
)

_card(
    "CmsSwap",
    "rates",
    "EUR-DUAL + RATE-VOLS",
    """
schedule = hlx.dates.schedule(dt.date(2026, 11, 4), dt.date(2031, 11, 4), "3M", hlx.Calendar("EUTA"), "ModFollowing")
fixed = hlx.legs.fixed_rate_leg(schedule, schedule.dates()[1:], "EUR", notional=20e6,
                                fixed_rate=0.0275, day_count="30E/360", direction="pay")
trade = hlx.products.cms_swap("EUR-EURIBOR-3M-IRS", "10Y", schedule, "ACT/360", notional=20e6,
                              other=fixed, spread=0.0, mean_reversion=0.01)
""",
)

_card(
    "InterestRateCapFloor",
    "rates",
    "USD-OIS + RATE-VOLS",
    """
trade = hlx.products.interest_rate_cap_floor(
    "USD-SOFR", dt.date(2026, 11, 4), dt.date(2031, 11, 4), notional=50e6, strike=0.0375, kind="cap", frequency="3M")
""",
)

_card(
    "EuropeanSwaption",
    "rates",
    "USD-OIS + RATE-VOLS",
    """
underlying = (hlx.templates.get("USD-SOFR-OIS").swap(valuation)
              .with_maturity("1Y5Y").with_notional(30e6).with_fixed_rate(0.0390).with_side("payer").build())
trade = hlx.products.european_swaption(underlying, dt.date(2027, 11, 2), strike=0.0390, side="payer")
""",
)

_card(
    "BermudanSwaption",
    "rates",
    "USD-OIS + HULL-WHITE",
    """
underlying = (hlx.templates.get("USD-SOFR-OIS").swap(valuation)
              .with_maturity("1Y5Y").with_notional(30e6).with_fixed_rate(0.0390).with_side("payer").build())
exercises = [dt.date(2027, 11, 2), dt.date(2028, 11, 2), dt.date(2029, 11, 1)]
trade = hlx.products.bermudan_swaption(underlying, exercises, strike=0.0390, side="payer")
""",
)

_card(
    "CallableSwap",
    "rates",
    "USD-OIS + HULL-WHITE",
    """
swap = (hlx.templates.get("USD-SOFR-OIS").swap(valuation)
        .with_maturity("6Y").with_notional(40e6).with_fixed_rate(0.0385).with_side("payer").build())
trade = hlx.products.callable_swap(swap, [dt.date(2028, 11, 2), dt.date(2029, 11, 1)], callable_by="holder")
""",
)

_card(
    "FloatFloatSwaption",
    "rates",
    "EUR-DUAL",
    """
trade = hlx.templates.get("EUR-EURIBOR-6M-3M-SWAPTION").float_float_swaption(
    dt.date(2027, 11, 2), dt.date(2027, 11, 4), dt.date(2032, 11, 4),
    notional=50e6, spread=-0.0008, normal_vol=0.0015, direction="receive")
""",
)

_card(
    "CurvePin",
    "rates",
    "USD-OIS",
    """
trade = hlx.products.curve_pin("USD", dt.date(2036, 11, 2), "zero_rate")
""",
)

_card(
    "FxForward",
    "fx",
    "USD-OIS + FX",
    """
trade = hlx.products.fx_forward("EUR", "USD", base_amount=25e6, contract_rate=1.1580, value_date=dt.date(2027, 5, 4))
""",
)

_card(
    "FxSwap",
    "fx",
    "USD-OIS + FX",
    """
near = hlx.products.fx_forward("EUR", "USD", base_amount=50e6, contract_rate=1.1437, value_date=dt.date(2026, 11, 4))
far = hlx.products.fx_forward("EUR", "USD", base_amount=-50e6, contract_rate=1.1690, value_date=dt.date(2027, 11, 4))
trade = hlx.products.fx_swap(near, far)
""",
)

_card(
    "FxExotic",
    "fx",
    "USD-OIS + FX",
    """
trade = hlx.products.fx_geometric_asian("EUR", "USD", base_amount=20e6,
                                          kind="call", expiry=dt.date(2027, 5, 3), strike=1.16)
""",
)

_card(
    "FxOption",
    "fx",
    "USD-OIS + FX",
    """
trade = hlx.products.fx_option("EUR", "USD", base_amount=20e6, kind="call",
                               expiry=dt.date(2027, 5, 3), value_date=dt.date(2027, 5, 5), strike=1.1600)
""",
)

_card(
    "Straddle",
    "fx",
    "USD-OIS + FX",
    """
terms = dict(base_amount=30e6, expiry=dt.date(2027, 2, 2), value_date=dt.date(2027, 2, 4), strike=1.1500)
trade = hlx.products.straddle(hlx.products.fx_option("EUR", "USD", kind="call", **terms),
                              hlx.products.fx_option("EUR", "USD", kind="put", **terms))
""",
)

_card(
    "CallableBond",
    "bonds",
    "USD-OIS + HULL-WHITE",
    """
bond = hlx.products.fixed_rate_bond("USD", dt.date(2025, 5, 15), dt.date(2035, 5, 15), coupon=0.045,
                                    frequency="semiannual", day_count="ACT/ACT.ICMA")

trade = hlx.products.callable_bond(bond, [{"date": dt.date(2030, 5, 15), "price": 100.0, "kind": "call"},
                                          {"date": dt.date(2032, 5, 15), "price": 100.0, "kind": "call"}])
""",
)

_card(
    "ZeroCouponBond",
    "bonds",
    "EUR-DUAL",
    """
trade = hlx.products.zero_coupon_bond("EUR", 108, valuation, dt.date(2027, 5, 5), face=1_000_000.0, discount_yield=0.0231)
""",
)

_card(
    "FloatingRateNote",
    "bonds",
    "EUR-DUAL",
    """
trade = hlx.products.floating_rate_note("EUR-EURIBOR-3M", dt.date(2026, 11, 16), dt.date(2031, 11, 16), quoted_margin=0.0065, face=100.0)
""",
)

_card(
    "InflationLinkedBond",
    "bonds",
    "USD-OIS + INFLATION",
    """
trade = hlx.products.inflation_linked_bond(
    "USD", "US-CPI-U", base_index=326.0, real_coupon=0.01625, lag_months=3, frequency="semiannual",
    day_count="ACT/ACT.ICMA", face=100.0, issue=dt.date(2025, 10, 15), maturity=dt.date(2035, 10, 15))
""",
)

_card(
    "PaymentInKindBond",
    "bonds",
    "EUR-DUAL",
    """
trade = hlx.products.payment_in_kind_bond("EUR", dt.date(2025, 5, 15), dt.date(2030, 5, 15), rate=0.095,
                                          frequency="semiannual", day_count="ACT/365.FIXED", face=15e6)
""",
)

_card(
    "StructuredNote",
    "bonds",
    "EUR-DUAL",
    """
target = hlx.Calendar("EUTA")
quarterly = hlx.dates.schedule(dt.date(2026, 11, 6), dt.date(2029, 11, 6), "3M", target)
coupons = hlx.legs.ibor_leg(quarterly, quarterly.payment_dates(0, target), "EUR", notional=8e6,
                            index="EUR-EURIBOR-3M", day_count="ACT/360", spread=0.0060, direction="receive")
trade = hlx.products.structured_note(coupons, face=8e6)
""",
)

_card(
    "AssetSwap",
    "bonds",
    "EUR-DUAL",
    """
bond = hlx.products.fixed_rate_bond("EUR", dt.date(2025, 11, 4), dt.date(2031, 11, 4), coupon=0.0325,
                                    frequency="annual", day_count="ACT/ACT.ICMA", face=10e6)

trade = hlx.products.asset_swap(hlx.products.callable_bond(bond, []), dt.date(2026, 11, 4), "EUR-EURIBOR-3M", "3M",
                                notional=10e6, dirty_price=101.20, spread=0.0050)
""",
)

_card(
    "CrossCurrencyAssetSwap",
    "bonds",
    "EUR-DUAL + FX",
    """
bond = hlx.products.fixed_rate_bond("EUR", dt.date(2025, 11, 4), dt.date(2031, 11, 4), coupon=0.0325,
                                    frequency="annual", day_count="ACT/ACT.ICMA", face=10e6)

trade = hlx.products.asset_swap(hlx.products.callable_bond(bond, []), dt.date(2026, 11, 4), "USD-SOFR", "3M",
                                notional=10e6, dirty_price=101.20, spread=0.0050, fx_rate=1.1437)
""",
)

_card(
    "RepackNote",
    "bonds",
    "EUR-DUAL + HULL-WHITE + CREDIT",
    """
bond = hlx.products.fixed_rate_bond("EUR", dt.date(2025, 11, 4), dt.date(2031, 11, 4), coupon=0.0325,
                                    frequency="annual", day_count="ACT/ACT.ICMA", face=10e6)

swap = hlx.products.asset_swap(hlx.products.callable_bond(bond, []), dt.date(2026, 11, 4), "EUR-EURIBOR-3M", "3M",
                               notional=10e6, dirty_price=100.0, spread=0.0065)
trade = hlx.products.repack_note(swap, "EXAMPLECO/SeniorUnSec/MM14/EUR", notional=10e6)
""",
)

_card(
    "BondOption",
    "bonds",
    "USD-OIS + BOND-REPO",
    """
bond = hlx.products.fixed_rate_bond("USD", dt.date(2025, 5, 15), dt.date(2035, 5, 15), coupon=0.045,
                                    frequency="semiannual", day_count="ACT/ACT.ICMA")

trade = hlx.products.bond_option(bond, dt.date(2027, 5, 3), strike=99.50, kind="call")
""",
)

_card(
    "BondFuturePosition",
    "bonds",
    "USD-OIS + BOND-REPO",
    """
delivery_month, delivery = dt.date(2027, 3, 1), dt.date(2027, 3, 31)
terms = {"A": (dt.date(2023, 11, 15), dt.date(2033, 11, 15), 0.04125),
         "B": (dt.date(2024, 8, 15), dt.date(2034, 8, 15), 0.03625)}
basket = []
for key, (issue, maturity, coupon) in terms.items():
    note = hlx.products.fixed_rate_bond("USD", issue, maturity, coupon=coupon, frequency="semiannual",
                                        day_count="ACT/ACT.ICMA")
    factor = hlx.products.cme_conversion_factor(coupon, maturity, delivery_month, rounding="quarter")
    basket.append({"bond": note, "conversion_factor": factor, "key": key})
future = hlx.products.bond_future(delivery, basket)
trade = hlx.products.bond_future_position(future, contracts=100.0, contract_size=100_000.0, traded_price=112.50)
""",
)

_card(
    "BondFutureOption",
    "bonds",
    "USD-OIS + BOND-REPO",
    """
trade = hlx.products.bond_future_option("CBOT-ZN-2027-03", dt.date(2027, 2, 19), strike=112.50, currency="USD",
                                        premium_style="futures_style")
""",
)

_card(
    "MortgagePool",
    "bonds",
    "USD-OIS",
    """
trade = hlx.products.mortgage_pool("USD", valuation, original_months=180, remaining_months=162,
                                   original_balance=800_000.0, factor=0.875, wac=0.058, pass_through=0.052,
                                   delay_days=12, psa=125.0)
""",
)

_card(
    "LatticeConvertible",
    "bonds",
    "USD-OIS + EQUITY",
    """
bond = hlx.products.fixed_rate_bond("USD", valuation, dt.date(2030, 11, 2), coupon=0.02,
                                     frequency="semiannual", day_count="30/360")
trade = hlx.products.lattice_convertible(bond, equity="NWND", conversion_ratio=1.0,
    conversion_start=valuation, credit_spread=0.012, steps=256, calls=[("2029-05-02", 105.0)])
""",
)

_card(
    "ConvertibleBond",
    "bonds",
    "USD-OIS + EQUITY",
    """
trade = hlx.templates.get("USD-CONVERTIBLE").convertible_bond(
    valuation, dt.date(2029, 11, 2), coupon=0.04, equity="NWND", conversion_ratio=1.0)
""",
)

_card(
    "CatastropheBond",
    "bonds",
    "USD-OIS",
    """
trade = hlx.templates.get("USD-CATASTROPHE").catastrophe_bond(
    valuation, dt.date(2029, 11, 2), coupon=0.09, intensity=0.05, loss_fraction=0.6)
""",
)

_card(
    "BondForward",
    "financing",
    "USD-OIS + BOND-REPO",
    """
bond = hlx.products.fixed_rate_bond("USD", dt.date(2025, 5, 15), dt.date(2035, 5, 15), coupon=0.045,
                                    frequency="semiannual", day_count="ACT/ACT.ICMA")

trade = hlx.products.bond_forward(bond, notional=10e6, strike=103.0, forward_date=dt.date(2027, 6, 1),
                                  settlement_date=dt.date(2027, 6, 1), repo_key="USD")
""",
)

_card(
    "BondTotalReturnSwap",
    "financing",
    "USD-OIS + BOND-REPO",
    """
bond = hlx.products.fixed_rate_bond("USD", dt.date(2025, 5, 15), dt.date(2035, 5, 15), coupon=0.045,
                                    frequency="semiannual", day_count="ACT/ACT.ICMA")

resets = [dt.date(2026, 11, 4), dt.date(2027, 2, 4), dt.date(2027, 5, 4), dt.date(2027, 8, 4), dt.date(2027, 11, 4)]
trade = hlx.products.bond_total_return_swap(bond, notional=10e6, initial_price=103.0, reset_schedule=resets,
                                            repo_key="USD")
""",
)

_card(
    "Repo",
    "financing",
    "USD-OIS + BOND-REPO",
    """
bond = hlx.products.fixed_rate_bond("USD", dt.date(2025, 5, 15), dt.date(2035, 5, 15), coupon=0.045,
                                    frequency="semiannual", day_count="ACT/ACT.ICMA")
gc = hlx.templates.get("USD-GC-REPO")

trade = gc.repo(valuation, "3M", side="repo", collateral=bond, price=101.50, rate=0.0390, face=20e6)
""",
)

_card(
    "OpenRepo",
    "financing",
    "USD-OIS + BOND-REPO",
    """
bond = hlx.products.fixed_rate_bond("USD", dt.date(2025, 5, 15), dt.date(2035, 5, 15), coupon=0.045,
                                    frequency="semiannual", day_count="ACT/ACT.ICMA")
gc = hlx.templates.get("USD-GC-REPO")

trade = gc.repo(valuation, "open", side="repo", collateral=bond, price=101.50, rate=0.0393, face=20e6)
""",
)

_card(
    "SecuritiesLoan",
    "financing",
    "USD-OIS + BOND-REPO",
    """
bond = hlx.products.fixed_rate_bond("USD", dt.date(2025, 5, 15), dt.date(2035, 5, 15), coupon=0.045,
                                    frequency="semiannual", day_count="ACT/ACT.ICMA")
gc = hlx.templates.get("USD-GC-REPO")

trade = gc.securities_loan(dt.date(2026, 11, 4), dt.date(2027, 2, 4), side="lend", security=bond, price=101.50,
                           face=10e6, fee=0.004)
""",
)

_card(
    "TriPartyRepo",
    "financing",
    "USD-OIS + BOND-REPO",
    """
bond = hlx.products.fixed_rate_bond("USD", dt.date(2025, 5, 15), dt.date(2035, 5, 15), coupon=0.045,
                                    frequency="semiannual", day_count="ACT/ACT.ICMA")
gc = hlx.templates.get("USD-GC-REPO")

trade = gc.tri_party_repo(dt.date(2026, 11, 4), dt.date(2027, 2, 4), side="reverse", cash=10e6,
                          repo_key="USD", allocation=[(bond, 6e6, 0.02), (bond, 5e6, 0.05)], rate=0.0390)
""",
)

_card(
    "MoneyMarket",
    "financing",
    "USD-OIS",
    """
schedule = hlx.dates.Schedule.from_dates([dt.date(2026 + i, 11, 4) for i in range(6)])
loan = hlx.products.money_market(schedule, "USD", kind="loan", direction="lend", notional=25e6, rate=0.0525,
                                 day_count="ACT/360")
trade = loan
""",
)

_card(
    "CallableMoneyMarket",
    "financing",
    "USD-OIS + HULL-WHITE",
    """
schedule = hlx.dates.Schedule.from_dates([dt.date(2026 + i, 11, 4) for i in range(6)])
loan = hlx.products.money_market(schedule, "USD", kind="loan", direction="lend", notional=25e6, rate=0.0525,
                                 day_count="ACT/360")

trade = hlx.products.callable_money_market(loan, [{"date": dt.date(2028, 11, 6), "price": 100.0, "kind": "call"},
                                                  {"date": dt.date(2029, 11, 5), "price": 100.0, "kind": "call"}])
""",
)

_card(
    "Fee",
    "financing",
    "EUR-DUAL",
    """
trade = hlx.products.fee("EUR", dt.date(2027, 1, 15), amount=-180_000.0)
""",
)

_card(
    "CreditDefaultSwap",
    "credit",
    "USD-OIS + CREDIT",
    """
cds = hlx.products.credit_default_swap(valuation, "NORTHWIND", "USD", "5Y", notional=10e6, coupon=0.0100)
trade = cds
""",
)

_card(
    "ConfiguredCds",
    "credit",
    "USD-OIS + CREDIT",
    """
cds = hlx.products.credit_default_swap(valuation, "NORTHWIND", "USD", "5Y", notional=10e6, coupon=0.0100)

trade = hlx.Book().add("CDS-1", cds, 1.0, cds_config=hlx.credit.IsdaCdsConfig()).trades()[0].instrument
""",
)

_card(
    "IndexCreditDefaultSwap",
    "credit",
    "USD-OIS + CREDIT",
    """
series = hlx.credit.on_the_run("CDX.NA.IG", valuation)
trade = hlx.products.index_credit_default_swap("CDX.NA.IG", valuation, series, "5Y", notional=25e6)
""",
)

_card(
    "CreditDefaultSwapOption",
    "credit",
    "USD-OIS + CREDIT",
    """
expiry = dt.date(2027, 3, 22)
underlying = hlx.products.credit_default_swap(expiry, "NORTHWIND", "USD", "5Y", notional=20e6, coupon=0.0100)
trade = hlx.products.credit_default_swap_option(underlying, expiry, strike=0.0150, side="payer")
""",
)

_card(
    "CdoTranche",
    "credit",
    "USD-OIS + CREDIT",
    """
series = hlx.credit.on_the_run("CDX.NA.IG", valuation)
trade = hlx.products.cdo_tranche("CDX.NA.IG", valuation, series, "5Y", pool_notional=50e6, attach=0.03, detach=0.07,
                                 coupon=0.0100)
""",
)

_card(
    "NthToDefaultSwap",
    "credit",
    "USD-OIS + CREDIT",
    """
trade = hlx.products.nth_to_default_swap(valuation, ["ORIOLE", "PELICAN", "QUILLON"], 1, "USD", "5Y",
                                         notional=10e6, coupon=0.0300, correlation_key="BIRDS")
""",
)

_card(
    "CreditLinkedNote",
    "credit",
    "USD-OIS + CREDIT",
    """
trade = hlx.products.credit_linked_note(valuation, "NORTHWIND", "USD", "5Y", notional=10e6, coupon=0.0550)
""",
)

_card(
    "CreditLinkedSwap",
    "credit",
    "USD-OIS + CREDIT",
    """
schedule = hlx.dates.Schedule.from_dates([dt.date(2026, 12, 21)] + [dt.date(2026 + i, 12, 20) for i in range(1, 6)])
coupons = hlx.legs.fixed_rate_leg(schedule, schedule.dates()[1:], "USD", notional=10e6, fixed_rate=0.05,
                                  day_count="30/360", direction="receive")
trade = hlx.products.credit_linked_swap("NORTHWIND/SeniorUnSec/XR14/USD", "USD", [(coupons, "contingent")])
""",
)

_card(
    "CreditLinkedMoneyMarket",
    "credit",
    "USD-OIS + CREDIT",
    """
schedule = hlx.dates.Schedule.from_dates([dt.date(2026 + i, 11, 4) for i in range(6)])
loan = hlx.products.money_market(schedule, "USD", kind="loan", direction="lend", notional=25e6, rate=0.0525,
                                 day_count="ACT/360")

trade = hlx.products.credit_linked_money_market(loan, "NORTHWIND/SeniorUnSec/XR14/USD")
""",
)

_card(
    "ZeroCouponInflationSwap",
    "inflation",
    "USD-OIS + INFLATION",
    """
trade = hlx.products.zero_coupon_inflation_swap("USD", "US-CPI-U", valuation, dt.date(2031, 11, 2),
                                                notional=25e6, fixed_rate=0.0245)
""",
)

_card(
    "YoyInflationSwap",
    "inflation",
    "USD-OIS + INFLATION",
    """
trade = hlx.products.yoy_inflation_swap("USD", "US-CPI-U", dt.date(2026, 11, 4), dt.date(2031, 11, 4),
                                        notional=25e6, fixed_rate=0.0245)
""",
)

_card(
    "ZeroCouponInflationCapFloor",
    "inflation",
    "USD-OIS + INFLATION",
    """
trade = hlx.products.zero_coupon_inflation_cap_floor("USD", "US-CPI-U", dt.date(2026, 11, 4), dt.date(2031, 11, 4),
                                                     notional=25e6, strike=0.0250, kind="cap")
""",
)

_card(
    "YoyInflationCapFloor",
    "inflation",
    "USD-OIS + INFLATION",
    """
trade = hlx.products.yoy_inflation_cap_floor("USD", "US-CPI-U", dt.date(2026, 11, 4), dt.date(2031, 11, 4),
                                             notional=25e6, strike=0.0250, kind="cap")
""",
)

_card(
    "EquityOption",
    "equity",
    "USD-OIS + EQUITY",
    """
trade = hlx.products.equity_option("NWND", "USD", strike=90.0, expiry=dt.date(2027, 11, 19), kind="call", quantity=10_000.0)
""",
)

_card(
    "EquityTotalReturnSwap",
    "equity",
    "USD-OIS + EQUITY",
    """
resets = [dt.date(2026, 11, 4), dt.date(2027, 2, 4), dt.date(2027, 5, 4), dt.date(2027, 8, 4)]
trade = hlx.products.equity_total_return_swap("NWND", "USD", quantity=10_000.0, initial_price=84.50,
                                              reset_schedule=resets, funding_rate=0.0410)
""",
)

_card(
    "BasketOption",
    "equity",
    "USD-OIS + EQUITY",
    """
assets = [dict(name="NWND", currency="USD", weight=1.0, volatility=0.28, yield_rate=0.0),
          dict(name="HLCN", currency="USD", weight=0.4, volatility=0.22, yield_rate=0.0)]
trade = hlx.products.basket_option(assets, "USD", expiry=dt.date(2027, 11, 19), kind="call", strike=90.0,
                                   payoff="best_of", correlations=[[1.0, 0.4], [0.4, 1.0]])
""",
)


FENCE = re.compile(r"```python\n(.*?)```", re.DOTALL)
REGION = re.compile(r"<!-- generated:start (\w+) -->\n.*?<!-- generated:end -->", re.DOTALL)
VALUATION = dt.date(2026, 11, 2)
#: Declared inputs that name a curve a recipe can build, by the recipe curve.
CURVE_NEEDS = {
    "discount": "discount",
    "foreign_discount": "discount",
    "projection": "projection",
    "second_projection": "projection",
}


def registered():
    """Every bookable product name, as the library's product vocabulary lists them."""
    return [str(kind) for kind in hlx.products.ProductKind.members()]


def compose():
    """The `compose` function the market templates page defines."""
    namespace = {"__name__": "__skill__"}
    for block in FENCE.findall((REF / "market_templates.md").read_text(encoding="utf-8")):
        exec(compile(block, "market_templates.md", "exec"), namespace)  # noqa: S102 - the page is the definition
    return namespace["compose"]


def representative(name):
    """The instrument a product's representative construction binds."""
    namespace = {"hlx": hlx, "dt": dt, "valuation": VALUATION}
    exec(compile(REPRESENTATIVE[name][2], name, "exec"), namespace)  # noqa: S102 - tracked construction
    trade = namespace["trade"]
    if str(trade.product()) != name:
        raise SystemExit(f"The construction for {name} builds {trade.product()}")
    return trade


def _recipes(needs):
    """Recipe key -> the declared curve inputs that key's quotes build."""
    built = {}
    for key, curve, role, template, _ in hlx.MarketContext(VALUATION).recipes().to_rows():
        for kind, need in needs:
            if CURVE_NEEDS.get(kind) == "discount" and curve == "discount" and need == key:
                built.setdefault(key, []).append(f"discount({need})")
            elif CURVE_NEEDS.get(kind) == "projection" and curve.startswith("projection("):
                index = curve[11:-1]
                index = index if index.startswith(f"{key}-") else f"{key}-{index}"
                if need == index or (role != "telescoping" and template.startswith(f"{need}-")):
                    built.setdefault(key, []).append(f"projection({need})")
    return {key: list(dict.fromkeys(curves)) for key, curves in built.items()}


def _terms(code):
    """Whether a construction takes its conventions from a trade template."""
    codes = []
    for found in re.findall(r'(?:templates\.get|hlx\.products\.\w+)\(\s*"([A-Z][A-Z0-9-]+)"', code):
        try:
            hlx.templates.get(found)
        except (KeyError, ValueError):
            continue
        codes.append(found)
    if not codes:
        return "Built from stated terms: no trade template applies to this construction."
    return (
        "Conventions come from the trade template "
        + ", ".join(f"`{c}`" for c in dict.fromkeys(codes))
        + "."
    )


def card(name, market_of):
    """The generated region of one product card."""
    _, template, code = REPRESENTATIVE[name]
    trade = representative(name)
    needs = list(dict.fromkeys(trade.market_data_needs()))
    market = market_of(template)
    trade.npv(market)  # the named template values the product, or this raises naming the gap
    measures = [
        row[0]
        for row in hlx.Book(market=market).add(name, trade, 1.0).available_measures().to_rows()
    ]
    recipes = _recipes(needs)
    covered = {curve for curves in recipes.values() for curve in curves}
    rest = [
        f"`{kind}({key})`"
        for kind, key in needs
        if f"{CURVE_NEEDS.get(kind)}({key})" not in covered
    ]
    recipe = (
        "; ".join(
            f"`{key}` builds " + ", ".join(f"`{curve}`" for curve in curves)
            for key, curves in sorted(recipes.items())
        )
        or "No recipe curve"
    )
    if rest:
        recipe += ". Bound by the template outside a recipe: " + ", ".join(rest)
    return "\n".join(
        [
            f"<!-- generated:start {name} -->",
            f"**Build.** `product()` reports `{name}`. {_terms(code)}",
            "",
            "```python",
            code,
            "```",
            "",
            "**Market needs.** " + ", ".join(f"`{kind}({key})`" for kind, key in needs),
            "",
            f"**Market template.** `{template}`",
            "",
            f"**Recipe.** {recipe}.",
            "",
            "**Measures.** " + ", ".join(f"`{m}`" for m in measures),
            "<!-- generated:end -->",
        ]
    )


def products():
    """Each product family page with its generated card regions refreshed."""
    missing = sorted(set(registered()) ^ set(REPRESENTATIVE))
    if missing:
        raise SystemExit(f"Registered products and representative constructions differ: {missing}")
    market_of = compose()
    pages = {}
    for family in sorted({family for family, _, _ in REPRESENTATIVE.values()}):
        path = REF / "products" / f"{family}.md"
        text = path.read_text(encoding="utf-8")
        marked = REGION.findall(text)
        expected = [name for name in registered() if REPRESENTATIVE[name][0] == family]
        if sorted(marked) != sorted(expected):
            raise SystemExit(
                f"{path.name} marks {sorted(marked)} and the family holds {sorted(expected)}"
            )
        pages[f"products/{family}.md"] = REGION.sub(lambda m: card(m[1], market_of), text)
    return pages


if __name__ == "__main__":
    for name, render in (("api", api), ("examples", examples), ("recipes", recipes)):
        (REF / f"{name}.md").write_text(render(), encoding="utf-8", newline="\n")
    for name, text in products().items():
        (REF / name).write_text(text, encoding="utf-8", newline="\n")
