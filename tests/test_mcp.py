import asyncio
import os
import sys
from importlib.util import find_spec

import pytest

from helixio_ai.core import PRODUCTS
from helixio_ai.requests import EXAMPLES, parse


def test_stdio():
    mcp = pytest.importorskip("mcp")
    from mcp.client.stdio import stdio_client

    async def run():
        settings = mcp.StdioServerParameters(
            command=sys.executable,
            args=["-m", "helixio_ai.server"],
            env={k: os.environ[k] for k in ["HELIXIO_EXAMPLES"] if k in os.environ},
        )
        async with (
            stdio_client(settings) as (reader, writer),
            mcp.ClientSession(reader, writer) as session,
        ):
            await session.initialize()
            assert {t.name for t in (await session.list_tools()).tools} == {
                "price_request",
                "search_templates",
                "value_templates",
                "analyze_book",
                "diagnose_request",
                "discover_products",
                "run_example",
                "calibrate_sofr",
                "market_history",
                "report_risk",
                "explain_portfolio",
                "scenario",
            }
            catalog = await session.call_tool("discover_products", {})
            assert {p["product"] for p in catalog.structuredContent["products"]} == set(PRODUCTS)
            curve = await session.call_tool("calibrate_sofr", {})
            assert len(curve.structuredContent["nodes"]) == 6
            positions = {"positions": [parse(text)[1] for text in EXAMPLES[:3]]}
            calls = [
                ("report_risk", positions, "dv01_usd_per_bp"),
                ("explain_portfolio", positions, "positions"),
                ("scenario", positions | {"shock": "fx", "size": 2.0}, "change_usd"),
            ]
            calls.extend(
                [
                    ("diagnose_request", {"text": EXAMPLES[0]}, "source"),
                    ("analyze_book", {"text": "Portfolio: " + EXAMPLES[0]}, "stages"),
                    ("search_templates", {"query": "FxOption"}, "products"),
                ]
            )
            if find_spec("helixio_connect"):
                calls.append(("market_history", {"date": "2026-09-25", "days": 1}, "snapshots"))
            if "HELIXIO_EXAMPLES" in os.environ:
                calls.append(("value_templates", parse("Native: Fee 1")[1], "positions"))
                calls.append(("run_example", {"product": "FxOption"}, "output"))
            for name, args, field in calls:
                result = await session.call_tool(name, args)
                assert not result.isError and result.structuredContent[field]
            for text, expected in [
                (EXAMPLES[0], "priced"),
                (EXAMPLES[3], "built"),
                ("Risk: " + "; ".join(EXAMPLES[:3]), "priced"),
                ("price a swap", "needs_input"),
            ]:
                result = await session.call_tool("price_request", {"text": text})
                assert not result.isError
                assert result.structuredContent["status"] == expected

    asyncio.run(asyncio.wait_for(run(), timeout=25))
