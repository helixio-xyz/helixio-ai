"""Optional stdio MCP entry point. No cloud client is created."""

from mcp.server.fastmcp import FastMCP

from .catalog import discover
from .core import definitions, execute
from .requests import request

server = FastMCP("HelixIO synthetic valuations")


@server.tool()
def price_request(text: str) -> dict[str, object]:
    """Pass one complete user request verbatim. Never fill missing terms.
    Examples: Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million
    or Buy EUR 1m forward at 1.11 USD per EUR on 2027-03-25.
    For bonds use 4.5% USD fixed bond issued 2025-05-15 due 2035-05-15 face USD 1m.
    Use Build the synthetic USD SOFR curve for curve nodes. For a book prefix
    semicolon-separated positions with Portfolio: or Risk:.
    """
    return request(text)


@server.tool()
def discover_products() -> dict[str, object]:
    """List fixed examples and the validated tool schemas."""
    return {"products": discover(), "tools": definitions()}


@server.tool()
def run_example(product: str) -> dict[str, object]:
    """Run one named, pinned synthetic example with its predefined inputs."""
    return execute("run_example", {"product": product})


@server.tool()
def calibrate_sofr() -> dict[str, object]:
    """Build the synthetic curve and check all calibration residuals."""
    return execute("build_sofr_curve", {"curve": "USD-SOFR-OIS"})


@server.tool()
def market_history(date: str, days: int) -> dict[str, object]:
    """Get synthetic USD discount nodes ending on the supplied ISO weekday."""
    return execute("market_history", {"date": date, "days": days})


@server.tool()
def report_risk(positions: list[dict[str, object]]) -> dict[str, object]:
    """Report USD book risk for explicitly supplied synthetic positions."""
    return execute("report_risk", {"positions": positions})


@server.tool()
def explain_portfolio(positions: list[dict[str, object]]) -> dict[str, object]:
    """Reconcile cash flows to each position's SOFR valuation."""
    return execute("explain_portfolio", {"positions": positions})


@server.tool()
def scenario(positions: list[dict[str, object]], shock: str, size: float) -> dict[str, object]:
    """Reprice for a parallel or twist move in bp or an fx move in percent."""
    return execute("shock_portfolio", {"positions": positions, "shock": shock, "size": size})


@server.tool()
def search_templates(query: str) -> dict[str, object]:
    """Find template defaults by domain, product or native constructor."""
    return {"products": discover(query)}


@server.tool()
def value_templates(positions: list[dict[str, object]]) -> dict[str, object]:
    """Value explicit native product, units and overrides on pinned example markets."""
    return execute("price_native", {"positions": positions})


@server.tool()
def analyze_book(text: str) -> dict[str, object]:
    """Validate, price, measure risk and explain a Portfolio: or Native: request."""
    from .sdk import workflow

    return {"stages": [s.model_dump() for s in workflow(text)]}


@server.tool()
def diagnose_request(text: str) -> dict[str, object]:
    """Check supplied terms, valuation readiness and missing measures."""
    from .sdk import diagnose

    return diagnose(text)


def main():
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
