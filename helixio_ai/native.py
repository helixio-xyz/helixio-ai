"""Validated product templates run separately from model and API processes."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from .catalog import INDEX, MARKET_DIGEST, REVISION, as_of, verified
from .core import ToolError


def run_group(name, positions):
    key, digest = INDEX[name]
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp)
        (dest / "market.py").write_bytes(verified("market/__init__", MARKET_DIGEST))
        (dest / "example.py").write_bytes(verified(key, digest))
        try:
            result = subprocess.run(
                [sys.executable, "-I", str(Path(__file__).with_name("native_worker.py").resolve())],
                cwd=tmp,
                input=json.dumps(positions, allow_nan=False),
                capture_output=True,
                text=True,
                timeout=60,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise ToolError(f"{name} exceeded the template execution limit") from exc
        if result.returncode:
            raise ToolError(
                f"{name} rejected the terms or market: "
                + (result.stderr.splitlines() or ["native worker stopped"])[-1][:180]
            )
    return json.loads(result.stdout)


def validate_positions(book):
    from .core import REGISTRY

    for p in book.positions:
        defaults = REGISTRY[p.product]["terms"]
        updates = {x.name: x.value for x in p.overrides}
        if len(updates) != len(p.overrides) or not updates.keys() <= defaults.keys():
            raise ToolError(f"{p.product} requires unique terms from {', '.join(defaults)}")
        if not p.units or (p.product == "CurvePin" and p.units != 1):
            raise ToolError("Supply nonzero units. A curve pin takes one unit.")
        for key, value in updates.items():
            if key == "kind":
                if value not in ("cap", "floor"):
                    raise ToolError("Choose cap or floor")
                continue
            if not isinstance(value, float) or abs(value) > 1e12:
                raise ToolError(f"Invalid number for {key}")
            if (
                key
                in (
                    "notional",
                    "face",
                    "base_amount",
                    "contracts",
                    "pool_notional",
                    "cash",
                    "quantity",
                    "nominal",
                    "original_balance",
                    "conversion_ratio",
                    "fx_rate",
                    "price",
                    "contract_rate",
                    "clean",
                    "dirty_price",
                    "initial_price",
                    "factor",
                    "normal_vol",
                )
                and value <= 0
            ):
                raise ToolError(f"{key} must be positive")
            if (
                key in ("factor", "attach", "detach", "fixed_recovery", "loss_fraction")
                and not 0 <= value <= 1
            ):
                raise ToolError(f"{key} must be a fraction")
            if key == "delta" and not 0 < value < 1:
                raise ToolError("Use unsigned fractional delta")
            if (
                key
                in (
                    "coupon",
                    "rate",
                    "spread",
                    "zero_rate",
                    "fixed_rate",
                    "funding_rate",
                    "credit_spread",
                    "fee",
                    "quoted_margin",
                    "real_coupon",
                    "struck_rate",
                    "normal_vol",
                    "discount_yield",
                    "wac",
                    "pass_through",
                    "intensity",
                )
                and abs(value) > 1
            ):
                raise ToolError(f"Use a decimal for {key}")
        if p.product == "CdoTranche":
            terms = defaults | updates
            if terms["attach"] >= terms["detach"]:
                raise ToolError("Attachment must be below detachment")


def price_native(book):
    import math

    from .core import REGISTRY

    grouped = {}
    for i, p in enumerate(book.positions):
        grouped.setdefault(p.product, []).append(
            (
                i,
                {
                    "product": p.product,
                    "units": p.units,
                    "terms": {x.name: x.value for x in p.overrides},
                },
            )
        )
    dates = {name: as_of(name) for name in grouped}
    if len(set(dates.values())) > 1:
        raise ToolError(
            "These templates use different valuation dates. Price them separately: "
            + ", ".join(f"{name} {date}" for name, date in sorted(dates.items()))
        )
    rows = [None] * len(book.positions)
    totals = {}
    for name, items in grouped.items():
        values = run_group(name, [p for _, p in items])
        for (i, p), row in zip(items, values, strict=True):
            if row["product"] != name or row["terms"] != REGISTRY[name]["terms"] | p["terms"]:
                raise ToolError(f"Unexpected native terms for {name}")
            rows[i] = row | {
                "id": str(i + 1),
                "example": INDEX[name][0],
                "source_sha256": INDEX[name][1],
            }
            if "npv" in row:
                totals.setdefault(row["currency"], []).append(row["npv"])
    return {
        "status": "priced" if totals else "built",
        "as_of": next(iter(dates.values())),
        "revision": REVISION,
        "market_sha256": MARKET_DIGEST,
        "market_mode": "per_template",
        "positions": rows,
        "totals_by_currency": {k: math.fsum(v) for k, v in totals.items()},
    }
