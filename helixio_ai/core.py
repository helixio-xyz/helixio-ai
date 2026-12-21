"""Small closed set of pricing tools on a fixed, synthetic market."""

import datetime as dt
import hashlib
import json
import math
from contextvars import ContextVar
from pathlib import Path
from typing import Literal

import helixio as h
from pydantic import BaseModel, ConfigDict, Field, ValidationError

AS_OF = dt.date(2026, 9, 25)
TENORS = ("1Y", "2Y", "3Y", "5Y", "10Y", "30Y")
QUOTES = (0.040, 0.041, 0.042, 0.043, 0.044, 0.045)


class ToolError(ValueError):
    """A validation failure that can be shown to a caller."""


class Terms(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False, frozen=True)


class Swap(Terms):
    """Price a spot-starting USD SOFR swap. Use percent points, so 4% is 4."""

    side: Literal["payer", "receiver"] = Field(description="Side of the fixed leg")
    tenor: Literal["1Y", "2Y", "3Y", "5Y", "10Y", "30Y"]
    notional_usd: float = Field(gt=0, le=1e12)
    fixed_percent: float = Field(ge=-10, le=30)


class Forward(Terms):
    """Price a deliverable EUR/USD forward. Side refers to EUR. Rate is USD per EUR."""

    side: Literal["buy", "sell"]
    amount_eur: float = Field(gt=0, le=1e12)
    usd_per_eur: float = Field(gt=0, le=100)
    value_date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")


class Bond(Terms):
    """Value a USD fixed bond with semiannual ACT/ACT.ICMA coupons. Use percent points."""

    face_usd: float = Field(gt=0, le=1e12)
    coupon_percent: float = Field(ge=0, le=30)
    issue: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    maturity: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")


class Curve(Terms):
    """Bootstrap the fixed synthetic USD SOFR par sheet and show its nodes."""

    curve: Literal["USD-SOFR-OIS"]


class Portfolio(Terms):
    """Value one to twenty positions on one SOFR market, preserving input order."""

    positions: list[Swap | Forward | Bond] = Field(min_length=1, max_length=20)


class Risk(Portfolio):
    """Report portfolio and per-position DV01, par DV01 and SOFR quote buckets."""


INDEX = json.loads(Path(__file__).with_name("catalog.json").read_text())
MARKET_DIGEST = INDEX.pop("_market")
PRODUCTS = tuple(INDEX)


REGISTRY = json.loads(Path(__file__).with_name("registry.json").read_text())


class Override(Terms):
    name: str = Field(pattern=r"^[a-z_]{1,40}$")
    value: float | Literal["cap", "floor"]


class NativePosition(Terms):
    product: Literal[*PRODUCTS]
    units: float = Field(ge=-1e6, le=1e6)
    overrides: list[Override] = Field(max_length=16)


class NativeBook(Terms):
    """Value explicit native templates in signed units. Use decimal rates. Preserve every named override."""

    positions: list[NativePosition] = Field(min_length=1, max_length=20)


class Demo(Terms):
    """Run one fixed synthetic HelixIO demonstration by exact product name. No custom inputs."""

    product: Literal[*PRODUCTS]


class Snapshot(Terms):
    """Get synthetic Connect USD discount history for up to ten weekdays ending on the date."""

    date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    days: int = Field(ge=1, le=10)


class Explain(Portfolio):
    """Reconcile each position's discounted cash flows to the shared SOFR book."""


class Scenario(Portfolio):
    """Reprice a book after a parallel or twist SOFR quote shock in bp, or EUR/USD spot change in percent."""

    shock: Literal["parallel", "twist", "fx"]
    size: float = Field(ge=-50, le=50)


class VolShock(Terms):
    """Change volatility in percentage points on the fixed synthetic EUR/USD call example."""

    points: float = Field(ge=-9, le=50)


class Clarify(Terms):
    """Request missing or ambiguous terms. Never guess a missing input."""

    missing: list[
        Literal[
            "product",
            "side",
            "tenor",
            "notional",
            "rate",
            "value_date",
            "currency",
            "issue",
            "maturity",
            "coupon",
            "face",
            "positions",
            "unsupported",
        ]
    ] = Field(min_length=1)


TOOLS = {
    "price_sofr_swap": Swap,
    "price_eurusd_forward": Forward,
    "price_usd_bond": Bond,
    "build_sofr_curve": Curve,
    "price_portfolio": Portfolio,
    "report_risk": Risk,
    "run_example": Demo,
    "price_native": NativeBook,
    "market_history": Snapshot,
    "explain_portfolio": Explain,
    "shock_portfolio": Scenario,
    "shock_fx_vol": VolShock,
    "clarify": Clarify,
}


def definitions():
    return [
        {"name": name, "description": model.__doc__, "parameters": model.model_json_schema()}
        for name, model in TOOLS.items()
    ]


def decode(raw: str):
    def unique(pairs):
        data = dict(pairs)
        if len(data) != len(pairs):
            raise ToolError("Duplicate JSON field")
        return data

    try:
        return json.loads(raw, object_pairs_hook=unique)
    except (json.JSONDecodeError, RecursionError) as exc:
        raise ToolError("Expected one JSON object") from exc


def validate(name, arguments):
    if not isinstance(name, str) or name not in TOOLS:
        raise ToolError("Unknown tool")
    try:
        terms = TOOLS[name].model_validate(arguments)
        if isinstance(terms, NativeBook):
            from .native import validate_positions

            validate_positions(terms)
        if isinstance(terms, Snapshot):
            day = dt.date.fromisoformat(terms.date)
            if day.weekday() >= 5 or not dt.date(2000, 1, 1) <= day <= AS_OF:
                raise ToolError("Choose a weekday from 2000 through the synthetic close")
        if (
            isinstance(terms, Scenario)
            and terms.shock == "fx"
            and not any(isinstance(x, Forward) for x in terms.positions)
        ):
            raise ToolError("An FX shock requires an FX position")
        for item in terms.positions if isinstance(terms, Portfolio) else [terms]:
            if isinstance(item, Forward):
                date = dt.date.fromisoformat(item.value_date)
                if date.weekday() >= 5 or date < _fx_market(h.MarketContext(AS_OF)).fx_settlement(
                    "EUR", "USD"
                ):
                    raise ToolError("Supply a weekday on or after spot settlement")
            if isinstance(item, Bond):
                issue, maturity = map(dt.date.fromisoformat, (item.issue, item.maturity))
                if not dt.date(1900, 1, 1) <= issue <= AS_OF < maturity <= dt.date(2126, 9, 25):
                    raise ToolError(
                        "Bond must be issued by the close and mature after it within the supported dates"
                    )
        return terms
    except ValidationError as exc:
        fields = sorted({str(err["loc"][0]) if err["loc"] else "arguments" for err in exc.errors()})
        raise ToolError("Missing or invalid fields: " + ", ".join(fields)) from exc
    except ToolError:
        raise
    except ValueError as exc:
        raise ToolError("Invalid calendar date") from exc


SHARED = ContextVar("sofr_context", default=None)


def _sofr():
    if SHARED.get() is not None:
        market, inputs = SHARED.get()
        return market, {"sofr_par_decimal": inputs["sofr_par_decimal"].copy()}
    quotes = dict(zip(TENORS, QUOTES, strict=True))
    market = h.MarketContext(AS_OF).with_recipe_quotes("USD", {"USD-SOFR-OIS": quotes})
    return market, {"sofr_par_decimal": quotes}


def _swap_trade(t):
    return h.templates.get("USD-SOFR-OIS").vanilla_swap(
        AS_OF, t.tenor, side=t.side, notional=t.notional_usd, fixed_rate=t.fixed_percent / 100
    )


def _swap(t):
    market, inputs = _sofr()
    trade = _swap_trade(t)
    book = h.Book([("swap", trade, 1.0)], market=market)
    risk = book.report([h.risk.rates.DV01]).one("value")
    return (
        trade.npv(market),
        {"dv01_usd_per_bp": risk},
        {k: v.isoformat() for k, v in trade.contract_dates()},
        inputs,
    )


FX_INPUTS = {"spot_usd_per_eur": 1.10, "eur_flat_decimal": 0.02}


def _fx_market(market):
    return market.with_discount(
        "EUR", h.curves.DiscountCurve.flat(AS_OF, FX_INPUTS["eur_flat_decimal"])
    ).with_fx_rates([("EUR", "USD", FX_INPUTS["spot_usd_per_eur"])])


def _fx_trade(t):
    date = dt.date.fromisoformat(t.value_date)
    amount = t.amount_eur if t.side == "buy" else -t.amount_eur
    return h.products.fx_forward(
        "EUR", "USD", base_amount=amount, contract_rate=t.usd_per_eur, value_date=date
    )


def _forward(t):
    usd = 0.04
    market = _fx_market(
        h.MarketContext(AS_OF).with_discount("USD", h.curves.DiscountCurve.flat(AS_OF, usd))
    )
    settle = market.fx_settlement("EUR", "USD")
    date = dt.date.fromisoformat(t.value_date)
    trade = _fx_trade(t)
    fwd = (
        market.fx_rate_today("EUR", "USD")
        * market.discount_factor("EUR", date)
        / market.discount_factor("USD", date)
    )
    return (
        trade.npv(market),
        {"forward_usd_per_eur": fwd},
        {"spot_settlement": settle.isoformat(), "value_date": t.value_date},
        FX_INPUTS | {"usd_flat_decimal": usd},
    )


def _bond(t):
    return h.products.fixed_rate_bond(
        "USD",
        dt.date.fromisoformat(t.issue),
        dt.date.fromisoformat(t.maturity),
        coupon=t.coupon_percent / 100,
        frequency="Semiannual",
        day_count="ACT/ACT.ICMA",
        face=t.face_usd,
    )


def _curve():
    market, inputs = _sofr()
    rows = market.curve("discount(USD)").nodes().to_dict()
    nodes = []
    for tenor, date, discount, zero in zip(
        TENORS, rows["date"], rows["discount_factor"], rows["zero_rate"], strict=True
    ):
        par = _swap_trade(
            Swap(
                side="receiver",
                tenor=tenor,
                notional_usd=1e6,
                fixed_percent=inputs["sofr_par_decimal"][tenor] * 100,
            )
        )
        residual = par.npv(market)
        if abs(residual) > 1e-6 or discount <= 0:
            raise ToolError("SOFR curve failed repricing")
        nodes.append(
            {
                "tenor": tenor,
                "date": date.isoformat(),
                "discount_factor": discount,
                "zero_rate_decimal": zero,
                "par_residual_usd_per_million": residual,
            }
        )
    return {"status": "built", "market": inputs, "nodes": nodes}


def _instrument(t):
    if isinstance(t, Swap):
        return _swap_trade(t)
    if isinstance(t, Forward):
        return _fx_trade(t)
    return _bond(t).instrument()


def _report(rows, key=None):
    names = {"NPV": "npv_usd", "DV01": "dv01_usd_per_bp", "PAR_DV01": "par_dv01_usd_per_bp"}
    result = {}
    for i, measure in enumerate(rows["measure"]):
        if key is not None and rows["trade"][i] != key:
            continue
        if measure == "PAR_LADDER":
            result.setdefault("sofr_buckets_usd_per_bp", {})[rows["label"][i]] = rows["value"][i]
        else:
            result[names[measure]] = rows["value"][i]
    if "par_dv01_usd_per_bp" in result:
        buckets = result["sofr_buckets_usd_per_bp"]
        if set(buckets) != set(TENORS) or not math.isclose(
            math.fsum(buckets.values()), result["par_dv01_usd_per_bp"], abs_tol=1e-6
        ):
            raise ToolError("Curve buckets failed reconciliation")
    return result


def _portfolio(t):
    market, inputs = _sofr()
    if any(isinstance(p, Forward) for p in t.positions):
        market = _fx_market(market)
        inputs.update(FX_INPUTS)
        inputs["spot_settlement"] = market.fx_settlement("EUR", "USD").isoformat()
    entries = [(str(i), _instrument(p), 1.0) for i, p in enumerate(t.positions, 1)]
    book = h.Book(entries, market=market)
    measures = [h.risk.NPV]
    if isinstance(t, Risk):
        measures.extend([h.risk.rates.DV01, h.risk.rates.PAR_DV01, h.risk.rates.PAR_LADDER])
    total = _report(book.report(measures).to_dict())
    rows = book.report_by_trade(measures).to_dict()
    positions = [{"id": key, **_report(rows, key)} for key, _, _ in entries]
    for metric, value in total.items():
        if isinstance(value, dict):
            for tenor, bucket in value.items():
                if not math.isclose(
                    math.fsum(p[metric][tenor] for p in positions), bucket, abs_tol=1e-5
                ):
                    raise ToolError("Position buckets failed reconciliation")
            continue
        if not math.isclose(math.fsum(p[metric] for p in positions), value, abs_tol=1e-5):
            raise ToolError("Position totals failed reconciliation")
    return {"status": "priced", "market": inputs, "positions": positions, **total}


def _value(terms):
    if isinstance(terms, NativeBook):
        from .native import price_native

        return price_native(terms)
    if isinstance(terms, Demo):
        from .catalog import demonstrate

        return demonstrate(terms.product)
    if isinstance(terms, (Snapshot, Scenario, VolShock, Explain)):
        from .analytics import analyze

        return analyze(terms)
    if isinstance(terms, Curve):
        return _curve()
    if isinstance(terms, Portfolio):
        return _portfolio(terms)
    if isinstance(terms, Bond):
        bond = _bond(terms)
        market, inputs = _sofr()
        pv = bond.npv(market)
        accrued = bond.accrued(AS_OF)
        dirty = pv / terms.face_usd * 100
        metrics = {
            "accrued_per_100": accrued,
            "dirty_per_100": dirty,
            "clean_per_100": dirty - accrued,
        }
        dates = {"issue": terms.issue, "maturity": terms.maturity}
    else:
        pv, metrics, dates, inputs = _swap(terms) if isinstance(terms, Swap) else _forward(terms)
    return {"status": "priced", "market": inputs, "dates": dates, "npv_usd": pv, **metrics}


def execute(name: str, arguments: dict) -> dict:
    """Execute one explicitly supplied tool request on the local synthetic market."""
    terms = validate(name, arguments)
    if isinstance(terms, Clarify):
        return {"status": "needs_input", "missing": terms.missing}
    try:
        result = _value(terms)
        json.dumps(result, allow_nan=False)
    except ToolError:
        raise
    except (h.CalibrationError, h.CurveError, h.ConvergenceError) as exc:
        raise ToolError(
            "Calibration failed. Check quote units, pillars and curve coverage."
        ) from exc
    except (
        h.MarketDataError,
        h.MissingFixingError,
        h.MissingMarketInputError,
        h.MissingFxRateError,
    ) as exc:
        raise ToolError(
            "Missing market input. Check currencies, fixing dates and curve coverage."
        ) from exc
    except (h.HelixError, ValueError, OverflowError) as exc:
        raise ToolError("Invalid or non-finite HelixIO result") from exc
    record = {
        "engine": "helixio",
        "version": h.__version__,
        "synthetic": True,
        "as_of": AS_OF.isoformat(),
        "tool": name,
        "trade": terms.model_dump(),
        **result,
    }

    record["audit"] = {"schema": 1, "sha256": fingerprint(record)}
    return record


def fingerprint(data):
    raw = json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()


def verify_record(record):
    if not isinstance(record, dict) or "audit" not in record:
        raise ToolError("Expected a versioned audit record")
    body = {k: v for k, v in record.items() if k != "audit"}
    if record["audit"] != {"schema": 1, "sha256": fingerprint(body)}:
        raise ToolError("Record digest mismatch")
    return body


def replay(record):
    body = verify_record(record)
    result = execute(body.get("tool"), body.get("trade"))
    if result.get("audit") != record["audit"]:
        raise ToolError("Replay differs from the recorded calculation")
    return result
