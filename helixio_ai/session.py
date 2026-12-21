"""Explicit, local follow-ups on a verified previous result."""

import re

from .core import ToolError, execute, replay, verify_record


def follow(record, text):
    prior = verify_record(record)
    action = " ".join(text.lower().split())
    if action == "repeat":
        return replay(record)
    if prior["tool"] == "market_history":
        if action.startswith("node "):
            for snap in prior["snapshots"]:
                for row in snap["nodes"]:
                    if action == f"node {snap['date']} {row['date']}":
                        return {
                            "status": "built",
                            "snapshot": snap["date"],
                            "node": row,
                            "parent": record["audit"],
                        }
        raise ToolError("Choose node AS_OF PILLAR from the recorded history")
    if prior.get("tool") == "price_native":
        if action not in ("risk", "explain", "portfolio"):
            raise ToolError("Native templates support risk, explain, portfolio and repeat")
        result = replay(record)
        if action == "portfolio":
            return result
        key = "dv01" if action == "risk" else "cashflows"
        return {
            "status": "priced",
            "source": result["audit"],
            "positions": [
                {
                    "id": p["id"],
                    "currency": p.get("currency"),
                    "available": key in p,
                    key: p.get(key),
                }
                for p in result["positions"]
            ],
        }
    trade = replay(record)["trade"]
    positions = trade.get("positions")
    if prior["tool"] in ("price_sofr_swap", "price_eurusd_forward", "price_usd_bond"):
        positions = [trade]
    if not positions:
        raise ToolError("Select a book or position first")
    args = {"positions": positions}
    command = {
        "risk": "report_risk",
        "explain": "explain_portfolio",
        "portfolio": "price_portfolio",
    }.get(action)
    if command:
        return execute(command, args)
    m = re.fullmatch(r"(parallel|twist|fx) ([+-]?\d+(?:\.\d+)?)(bp|%)", action)
    if m and (m[1] == "fx") == (m[3] == "%"):
        return execute("shock_portfolio", args | {"shock": m[1], "size": float(m[2])})
    raise ToolError("Choose repeat, portfolio, risk, explain or a shock")
