"""Check the figures in the README's assistant examples."""

import datetime
import pathlib

import helixio as hlx

from helixio_ai.requests import request

README = pathlib.Path(__file__).resolve().parents[1] / "README.md"


def test_the_mcp_example_gives_the_figures_the_readme_states():
    result = request("Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million")
    npv, dv01 = (f"{abs(result[k]):,.2f}" for k in ("npv_usd", "dv01_usd_per_bp"))
    assert result["npv_usd"] < 0 and result["dv01_usd_per_bp"] < 0
    expected = f"The NPV is USD \u2212{npv} and the DV01 is USD \u2212{dv01} per basis point."
    assert expected in README.read_text(encoding="utf-8")


def test_the_asset_swap_example_gives_the_spreads_the_readme_states():
    products, dates = hlx.products, hlx.dates
    day, settle, face = datetime.date(2026, 11, 2), datetime.date(2026, 11, 4), 10_000_000
    quotes = {"1Y": 0.0381, "2Y": 0.0375, "3Y": 0.0373, "5Y": 0.0377, "7Y": 0.0384, "10Y": 0.0395}
    market = hlx.MarketContext(day).with_recipe_quotes("USD", {"USD-SOFR-OIS": quotes})
    bond = products.fixed_rate_bond(
        "USD",
        settle,
        datetime.date(2031, 11, 4),
        coupon=0.045,
        face=face,
        frequency=dates.Frequency.SemiAnnual,
        day_count=dates.DayCountFraction.Thirty360,
    )
    readme = README.read_text(encoding="utf-8")
    for tenor, rate in quotes.items():
        assert f"{tenor} {rate:.2%}" in readme
    for price in (99, 100, 101):
        swap = products.asset_swap(
            products.callable_bond(bond, []),
            settle,
            "USD-SOFR",
            dates.Frequency.Quarterly,
            notional=face,
            dirty_price=price,
            spread=0.0,
        )
        assert f"| {price} | SOFR {swap.par_spread(market) * 1e4:+.1f}bp |" in readme
