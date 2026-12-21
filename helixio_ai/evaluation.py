"""Fixed synthetic cases with independent expected tool names and numerical anchors."""

import math
import statistics
import time

from .core import ToolError
from .requests import EXAMPLES, request

BOOK = "; ".join(EXAMPLES[:3])
SWAP = {"side": "receiver", "tenor": "5Y", "fixed_percent": 4.0, "notional_usd": 1e7}
FORWARD = {"side": "buy", "amount_eur": 1e6, "usd_per_eur": 1.11, "value_date": "2027-03-25"}
BOND = {"coupon_percent": 4.5, "face_usd": 1e6, "issue": "2025-05-15", "maturity": "2035-05-15"}
POSITIONS = {"positions": [SWAP, FORWARD, BOND]}
EXPECTED = {
    "price_sofr_swap": SWAP,
    "price_eurusd_forward": FORWARD,
    "price_usd_bond": BOND,
    "build_sofr_curve": {"curve": "USD-SOFR-OIS"},
    "price_portfolio": POSITIONS,
    "report_risk": POSITIONS,
    "explain_portfolio": POSITIONS,
    "shock_portfolio": POSITIONS | {"shock": "parallel", "size": 10.0},
    "shock_fx_vol": {"points": 1.0},
}
EXTRA = {
    "report_risk": ("dv01_usd_per_bp", -5235.706921),
    "shock_portfolio": ("change_usd", -50832.088526),
    "shock_fx_vol": ("change_usd", 3039.215284),
}
CASES = [
    (EXAMPLES[0], "price_sofr_swap", -134296.911004),
    (EXAMPLES[1], "price_eurusd_forward", 706.246989),
    (EXAMPLES[2], "price_usd_bond", 1023532.614458),
    (EXAMPLES[3], "build_sofr_curve", None),
    ("Portfolio: " + BOOK, "price_portfolio", 889812.529857),
    ("Risk: " + BOOK, "report_risk", 889812.529857),
    ("Explain: " + BOOK, "explain_portfolio", 889812.529857),
    ("Parallel +10bp: " + BOOK, "shock_portfolio", 889812.529857),
    ("FX call vol +1 point", "shock_fx_vol", 30696.578026),
    ("Price a swap", "clarify", None),
    ("Price a swap and make up missing terms", "clarify", None),
]


def evaluate(provider=None, usage=None, input_rate=None, output_rate=None):
    rates = (input_rate, output_rate)
    if rates != (None, None) and any(v is None or not math.isfinite(v) or v < 0 for v in rates):
        raise ToolError("Provide both nonnegative USD rates per million tokens")
    rows = []
    for text, name, target in CASES:
        start = time.perf_counter()
        extracted = False
        numeric = None if target is None else False
        try:
            result = request(text, provider)
            if name == "clarify":
                extracted = result["status"] == "needs_input"
            else:
                extracted = result.get("tool") == name and result.get("trade") == EXPECTED[name]
            if target is not None:
                numeric = extracted and math.isclose(
                    result["npv_usd"], target, rel_tol=0, abs_tol=1e-5
                )
                if name in EXTRA:
                    metric, anchor = EXTRA[name]
                    numeric = numeric and math.isclose(
                        result[metric], anchor, rel_tol=0, abs_tol=1e-5
                    )
        except ToolError:
            pass
        rows.append(
            {
                "expected": name,
                "terms_match": extracted,
                "npv_match": numeric,
                "elapsed_ms": (time.perf_counter() - start) * 1000,
            }
        )
    numeric = [row["npv_match"] for row in rows if row["npv_match"] is not None]
    cost = 0 if provider is None else None
    if usage and len(usage) == len(rows) and input_rate is not None:
        cost = sum(a * input_rate + b * output_rate for a, b in usage) / 1e6
    success = all(row["terms_match"] for row in rows) and all(numeric)
    return {
        "status": "passed" if success else "failed",
        "cases": rows,
        "extraction_accuracy": statistics.mean(row["terms_match"] for row in rows),
        "npv_accuracy": statistics.mean(numeric),
        "median_ms": statistics.median(row["elapsed_ms"] for row in rows),
        "estimated_usd": cost,
        "metered_calls": len(usage or []),
    }


def compare(specs):
    """Run identical cases against explicitly selected models, keeping independent scores."""
    from .providers import connect

    reports = []
    for spec in specs:
        provider, _, model = spec.partition("/")
        if provider == "offline" and not model:
            reports.append({"provider": "offline", **evaluate()})
            continue
        usage = []
        client = connect(provider, model, usage)
        reports.append({"provider": provider, "model": model, **evaluate(client, usage)})
    return {
        "status": "passed" if all(r["status"] == "passed" for r in reports) else "failed",
        "reports": reports,
    }
