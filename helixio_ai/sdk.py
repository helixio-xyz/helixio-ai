"""Typed, local SDK. Each workflow has its own synthetic curve snapshot."""

from collections.abc import Iterator
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from . import core as c
from .requests import parse, request


class Audit(BaseModel):
    schema_version: int = Field(alias="schema")
    sha256: str


class Valuation(BaseModel):
    model_config = ConfigDict(extra="allow", allow_inf_nan=False)
    status: Literal["priced", "built", "demonstrated", "needs_input", "needs_confirmation"]
    tool: str | None = None
    as_of: str | None = None
    npv_usd: float | None = None
    dv01_usd_per_bp: float | None = None
    totals_by_currency: dict[str, float] | None = None
    positions: list[dict] | None = None
    audit: Audit | None = None


class Stage(BaseModel):
    stage: Literal["validated", "valuation", "risk", "explanation", "diagnostic"]
    data: dict
    snapshot: str | None = None


def ask(text: str) -> Valuation:
    return Valuation.model_validate(request(text))


def native(positions: list[c.NativePosition]) -> Valuation:
    return Valuation.model_validate(
        c.execute("price_native", {"positions": [p.model_dump() for p in positions]})
    )


def steps(text: str) -> Iterator[Stage]:
    if not isinstance(text, str) or not 1 <= len(text) <= 2000:
        raise c.ToolError("Supply a request of 1 to 2000 characters")
    parsed = parse(text)
    if not parsed:
        raise c.ToolError(
            "Use Portfolio: followed by complete positions or Native: followed by templates and units"
        )
    name, args = parsed
    terms = c.validate(name, args)
    if isinstance(terms, c.NativeBook):
        yield Stage(stage="validated", data=terms.model_dump())
        result = c.execute(name, args)
        yield Stage(stage="valuation", data=result)
        for stage, key in [("risk", "dv01"), ("explanation", "cashflows")]:
            items = [
                {
                    "id": r["id"],
                    key: r.get(key),
                    "currency": r.get("currency"),
                    "available": key in r,
                }
                for r in result["positions"]
            ]
            yield Stage(stage=stage, data={"positions": items, "source": result["audit"]})
        return
    if name not in ("price_portfolio", "report_risk", "explain_portfolio"):
        raise c.ToolError("Use a Portfolio: or Native: request for a workflow")
    shared = c._sofr()
    snapshot = c.fingerprint({"date": c.AS_OF.isoformat(), "market": shared[1], "fx": c.FX_INPUTS})
    yield Stage(stage="validated", data=terms.model_dump(), snapshot=snapshot)
    for stage, tool in [
        ("valuation", "price_portfolio"),
        ("risk", "report_risk"),
        ("explanation", "explain_portfolio"),
    ]:
        token = c.SHARED.set(shared)
        try:
            data = c.execute(tool, args)
        finally:
            c.SHARED.reset(token)
        yield Stage(stage=stage, data=data, snapshot=snapshot)


def workflow(text: str) -> list[Stage]:
    return list(steps(text))


def diagnose(text: str) -> dict:
    try:
        result = request(text)
        if result["status"] == "needs_input":
            return {
                "status": "needs_input",
                "reason": "Incomplete or unsupported terms",
                "examples": result["examples"],
            }
        gaps = []
        if result.get("tool") == "price_native":
            for p in result["positions"]:
                missing = [k for k in ("cashflows", "dv01") if k not in p]
                if missing:
                    gaps.append(
                        {
                            "id": p["id"],
                            "unavailable": missing,
                            "required_market": p.get("needs", []),
                        }
                    )
        return {"status": "ok", "source": result["audit"], "gaps": gaps}
    except c.ToolError as exc:
        return {"status": "error", "reason": str(exc)}
