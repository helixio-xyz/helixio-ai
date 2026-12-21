"""Isolated runner. Only the digest-verified example and market are placed in cwd."""

import ast
import contextlib
import inspect
import io
import json
import math
import sys
from pathlib import Path

import helixio as h

# Each selector is pinned to a specific constructor in the reviewed example.
SELECT = {
    "CreditDefaultSwap": 5,
    "ConfiguredCds": 5,
    "MoneyMarket": 1,
    "BermudanSwaption": 8,
    "YoyInflationSwap": 3,
}
# Select the named payoff when examples build several related instruments.
NAMED = {
    "CreditLinkedSwap": "investor",
    "FxExotic": "digital",
    "LatticeConvertible": "lattice",
    "ZeroCouponInflationSwap": "trade",
}
MARKETS = {
    "AssetSwap": "one_curve",
    "CrossCurrencyAssetSwap": "usd",
    "CreditLinkedMoneyMarket": "risky",
    "CallableMoneyMarket": "lattice",
}
FIELDS = {
    "notional",
    "dirty_price",
    "spread",
    "strike",
    "contracts",
    "traded_price",
    "initial_price",
    "coupon",
    "intensity",
    "loss_fraction",
    "pool_notional",
    "attach",
    "detach",
    "conversion_ratio",
    "fx_rate",
    "quantity",
    "funding_rate",
    "amount",
    "normal_vol",
    "quoted_margin",
    "face",
    "struck_rate",
    "base_amount",
    "contract_rate",
    "delta",
    "real_coupon",
    "credit_spread",
    "rate",
    "original_balance",
    "wac",
    "pass_through",
    "factor",
    "psa",
    "price",
    "nominal",
    "fee",
    "cash",
    "fixed_rate",
    "discount_yield",
}


class Capture(ast.NodeTransformer):
    """Retain the original arguments of constructors without altering their results."""

    def visit_Call(self, node):
        self.generic_visit(node)
        return ast.copy_location(
            ast.Call(ast.Name("_capture", ast.Load()), [node.func, *node.args], node.keywords), node
        )


def prepare(product):
    calls = {}
    matches = []
    target = "CreditDefaultSwap" if product == "ConfiguredCds" else product

    def capture(fn, /, *args, **kwargs):
        result = fn(*args, **kwargs)
        if id(result) not in calls and (
            isinstance(result, h.Instrument) or getattr(fn, "__name__", None) == "fixed_rate_bond"
        ):
            calls[id(result)] = (result, fn, args, kwargs)
            if isinstance(result, h.Instrument) and result.product().code() == target:
                matches.append(result)
        return result

    scope = {"_capture": capture}
    tree = ast.fix_missing_locations(Capture().visit(ast.parse(Path("example.py").read_text())))
    with contextlib.redirect_stdout(io.StringIO()):
        # Only the pinned source is compiled. Numeric overrides are applied afterward.
        exec(compile(tree, "example.py", "exec"), scope)  # noqa: S102
    market = scope[MARKETS.get(product, "market")]
    if product == "MarketBond":
        bond = scope["bond"]
        return (
            market,
            {"clean": bond.clean},
            lambda terms: bond.with_price(terms["clean"]),
            "MarketBond.with_price",
        )
    if product == "OvernightIndexedSwap":
        # Rebuild the fresh receiver in step 2, never the seasoned payer or hedge.
        def receiver(terms):
            return (
                scope["ten_year"]
                .with_notional(terms["notional"])
                .with_fixed_rate(terms["fixed_rate"])
                .with_side(h.products.Side.Receiver)
                .build()
            )

        return market, {"notional": 1e6, "fixed_rate": 0.041}, receiver, "USD-SOFR-OIS"
    if product == "VanillaSwap":
        return (
            market,
            {"rate": 0.025},
            lambda terms: scope["struck"](terms["rate"], "receiver"),
            "struck",
        )
    if product == "CallableSwap":
        return (
            market,
            {"rate": scope["RATE"]},
            lambda terms: scope["callable_payer"]("holder", terms["rate"]),
            "callable_payer",
        )
    if product == "Straddle":

        def straddle(t):
            return h.products.straddle(
                *(scope["option"](side, strike=t["strike"]) for side in ("call", "put"))
            )

        return market, {"strike": scope["dns"]}, straddle, "straddle"
    if product == "CurvePin":
        return (
            market,
            {"zero_rate": scope["VIEW"]},
            lambda t: h.calibration.curve(
                scope["MARKET_DATE"],
                [
                    *scope["calibration_instruments"],
                    h.calibration.CalibrationInstrument.priced(
                        scope["FAR"], matches[0], t["zero_rate"], 1.0
                    ),
                ],
            ).curve(),
            "curve_pin",
        )
    item = scope[NAMED[product]] if product in NAMED else matches[SELECT.get(product, 0)]

    def binding(obj):
        _, fn, args, kwargs = calls[id(obj)]
        return fn, inspect.signature(fn).bind(*args, **kwargs)

    fn, bound = binding(item)
    child = {
        "RepackNote": "asset_swap",
        "CallableBond": "bond",
        "CallableMoneyMarket": "money_market",
        "CreditLinkedMoneyMarket": "money_market",
        "FxSwap": "far",
    }.get(product)
    src = binding(bound.arguments[child])[1] if child else bound
    fields = {k: v for k, v in src.arguments.items() if k in FIELDS and type(v) in (float, int)}
    if product.endswith("CapFloor"):
        fields["kind"] = str(src.arguments["kind"])
    if product == "RepackNote":
        fields = {"spread": fields["spread"]}
    if product == "FxSwap":
        fields = {"contract_rate": fields["contract_rate"]}
    if product == "CreditLinkedSwap":
        fields = {"fixed_recovery": scope["RECOVERY"]}

    def build(terms):
        factory, params = binding(item)
        if child:
            make_child, inner = binding(params.arguments[child])
            inner.arguments.update(terms)
            params.arguments[child] = make_child(*inner.args, **inner.kwargs)
        else:
            params.arguments.update(terms)
        return factory(*params.args, **params.kwargs)

    return market, fields, build, fn.__name__


def evaluate(product, prepared, position):
    market, defaults, build, factory = prepared
    terms = defaults | position["terms"]
    if set(terms) != set(defaults):
        raise ValueError("unknown term")
    instrument = build(terms)
    units = position["units"]
    out = {"product": product, "factory": factory, "terms": terms, "units": units}
    if product == "MarketBond":
        return out | {
            "currency": "USD",
            "npv": instrument.dirty * units,
            "unit": "per_100_face",
            "clean": instrument.clean,
            "yield_decimal": instrument.yield_to_maturity(),
            "dv01": instrument.dv01() * units,
        }
    if product == "CurvePin":
        return out | {
            "unit": "discount_factor",
            "value": instrument.nodes().to_dict()["discount_factor"][-1],
        }
    expected = "CreditDefaultSwap" if product == "ConfiguredCds" else product
    if instrument.product().code() != expected:
        raise ValueError("product changed")
    config = (
        {"cds_config": h.credit.IsdaCdsConfig.no_bias_piecewise()}
        if product == "ConfiguredCds"
        else {}
    )
    value = instrument.npv(market, **config) * units
    out.update(
        currency=instrument.npv_currency(),
        npv=value,
        unit="currency",
        needs=instrument.market_data_needs(),
    )
    if config:
        out["configuration"] = "no_bias_piecewise"
        return out
    try:
        book = h.Book([("position", instrument, units)], market=market)
        risk = book.report([h.risk.rates.DV01]).one("value")
        if math.isfinite(risk):
            out["dv01"] = risk
    except h.HelixError:
        pass
    try:
        flows = instrument.cashflow_records(market).to_dict()
        if (
            flows["pv"]
            and all(v is not None for v in flows["pv"])
            and math.isclose(math.fsum(flows["pv"]) * units, value, abs_tol=1e-6)
        ):
            out["cashflows"] = [
                {"date": str(d), "pv": v * units}
                for d, v in zip(flows["payment_date"], flows["pv"], strict=True)
            ]
    except h.HelixError:
        pass
    return out


if __name__ == "__main__":
    sys.path.insert(0, ".")
    positions = json.load(sys.stdin)
    product = positions[0]["product"]
    prepared = prepare(product)
    print(json.dumps([evaluate(product, prepared, p) for p in positions], allow_nan=False))
