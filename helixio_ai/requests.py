"""Verify tool calls against complete offline request forms."""

import re
from collections.abc import Callable
from decimal import Decimal

from .core import PRODUCTS, ToolError, execute, validate

AMOUNT = r"(?P<amount>\d+(?:\.\d+)?)\s*(?P<scale>million|m|k)?"
SWAP = re.compile(
    rf"(?:price )?(?P<side>receive|pay)(?: fixed)? (?P<rate>-?\d+(?:\.\d+)?)% "
    rf"on (?:a )?(?P<years>\d+)(?:y|[- ]year) usd sofr swap (?:for|of) (?:usd )?{AMOUNT}"
)
FX = re.compile(
    rf"(?:price )?(?P<side>buy|sell) eur {AMOUNT} (?:forward )?at (?P<rate>\d+(?:\.\d+)?) "
    r"usd per eur (?:on|for) (?P<date>\d{4}-\d{2}-\d{2})"
)
BOND = re.compile(
    rf"(?:price )?(?P<rate>\d+(?:\.\d+)?)% usd fixed bond issued (?P<issue>\d{{4}}-\d{{2}}-\d{{2}}) "
    rf"due (?P<maturity>\d{{4}}-\d{{2}}-\d{{2}}) face usd {AMOUNT}"
)
EXAMPLES = [
    "Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million",
    "Buy EUR 1m forward at 1.11 USD per EUR on 2027-03-25",
    "4.5% USD fixed bond issued 2025-05-15 due 2035-05-15 face USD 1m",
    "Build the synthetic USD SOFR curve",
]


def parse(text):
    normalized = " ".join(text.lower().split()).removesuffix(".")
    if normalized == EXAMPLES[3].lower():
        return "build_sofr_curve", {"curve": "USD-SOFR-OIS"}
    if normalized.startswith("native: "):
        positions = []
        names = {name.lower(): name for name in PRODUCTS}
        for part in normalized[8:].split(";"):
            tokens = part.split()
            if (
                len(tokens) < 2
                or tokens[0] not in names
                or not re.fullmatch(r"[+-]?\d+(?:\.\d+)?", tokens[1])
            ):
                return None
            overrides = []
            for token in tokens[2:]:
                match = re.fullmatch(r"([a-z_]+)=(cap|floor|[+-]?\d+(?:\.\d+)?)", token)
                if not match:
                    return None
                overrides.append(
                    {
                        "name": match[1],
                        "value": match[2] if match[2] in ("cap", "floor") else float(match[2]),
                    }
                )
            positions.append(
                {"product": names[tokens[0]], "units": float(tokens[1]), "overrides": overrides}
            )
        return "price_native", {"positions": positions}
    if normalized.startswith("example "):
        for name in PRODUCTS:
            if normalized == "example " + name.lower():
                return "run_example", {"product": name}
        return None
    if m := re.fullmatch(r"usd history (\d+) days? ending (\d{4}-\d{2}-\d{2})", normalized):
        return "market_history", {"days": int(m[1]), "date": m[2]}
    if m := re.fullmatch(r"fx call vol ([+-]?\d+(?:\.\d+)?) points?", normalized):
        return "shock_fx_vol", {"points": float(m[1])}
    if m := re.fullmatch(r"(parallel|twist|fx) ([+-]?\d+(?:\.\d+)?)(bp|%): (.+)", normalized):
        if (m[1] == "fx") != (m[3] == "%"):
            return None
        book = parse("portfolio: " + m[4])
        if book:
            return "shock_portfolio", book[1] | {"shock": m[1], "size": float(m[2])}
        return None
    for prefix, tool in [
        ("portfolio: ", "price_portfolio"),
        ("risk: ", "report_risk"),
        ("explain: ", "explain_portfolio"),
    ]:
        if normalized.startswith(prefix):
            items = [_position(part.strip()) for part in normalized[len(prefix) :].split(";")]
            if not all(items):
                return None
            return tool, {"positions": [args for _, args in items]}
    return _position(normalized)


def _position(normalized):
    match = SWAP.fullmatch(normalized) or FX.fullmatch(normalized) or BOND.fullmatch(normalized)
    if not match:
        return None
    multiplier = {None: 1, "k": 1000, "m": 1_000_000, "million": 1_000_000}[match["scale"]]
    amount = float(Decimal(match["amount"]) * multiplier)
    rate = float(match["rate"])
    if match.re is BOND:
        return "price_usd_bond", {
            "issue": match["issue"],
            "maturity": match["maturity"],
            "coupon_percent": rate,
            "face_usd": amount,
        }
    if match.re is SWAP:
        return "price_sofr_swap", {
            "side": "receiver" if match["side"] == "receive" else "payer",
            "fixed_percent": rate,
            "notional_usd": amount,
            "tenor": match["years"] + "Y",
        }
    return "price_eurusd_forward", {
        "side": match["side"],
        "amount_eur": amount,
        "usd_per_eur": rate,
        "value_date": match["date"],
    }


def request(text: str, provider: Callable | None = None) -> dict:
    """Free-form model proposals always require review if they cannot be cross-checked."""
    if not isinstance(text, str) or not 0 < len(text.strip()) or len(text) > 2000:
        raise ToolError("Supply a request of 1 to 2000 characters")
    expected = parse(text)
    if provider is None:
        if expected is None:
            return {
                "status": "needs_input",
                "message": "Supply a complete example or prefix semicolon-separated positions with Portfolio: or Risk:",
                "examples": EXAMPLES,
            }
        return execute(*expected)
    name, args = provider(text)
    terms = validate(name, args)
    if name == "clarify":
        return execute(name, args)
    if not expected:
        return {
            "status": "needs_confirmation",
            "proposal": {"name": name, "arguments": terms.model_dump()},
            "message": "Verify all terms against your request before using the structured price command.",
        }
    if expected[0] != name or validate(*expected) != terms:
        raise ToolError("Model terms disagree with the original request")
    return execute(name, args)
