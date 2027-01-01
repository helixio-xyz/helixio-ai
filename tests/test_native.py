import json
import math

import pytest

from helixio_ai import ToolError, core, replay, request, sdk
from helixio_ai.catalog import discover
from helixio_ai.evaluation import BOOK, compare
from helixio_ai.requests import parse


def test_registry():
    assert set(core.REGISTRY) == set(core.INDEX)
    assert all(p["terms"] for p in discover())
    assert "CreditDefaultSwap" in [p["product"] for p in discover("credit default")]
    assert not discover("unknown template")


@pytest.mark.parametrize("name", core.PRODUCTS)
def test_native_terms(name):
    schema = core.REGISTRY[name]
    positions = [{"product": name, "units": 1.0, "overrides": []}]
    for key, default in schema["terms"].items():
        v = "floor" if key == "kind" else default * 1.01 if default else 0.001
        positions.append({"product": name, "units": 1.0, "overrides": [{"name": key, "value": v}]})
    r = core.execute("price_native", {"positions": positions})
    rows = r["positions"]
    assert rows[0]["terms"] == schema["terms"]
    assert rows[0]["factory"] == schema["factory"]
    assert all(math.isfinite(row.get("npv", row.get("value"))) for row in rows)
    assert any(
        row.get("npv", row.get("value")) != rows[0].get("npv", rows[0].get("value"))
        for row in rows[1:]
    )
    assert all(row["terms"] != schema["terms"] for row in rows[1:])


def test_signed_and_grouped():
    r = request("Native: FxOption 1 delta=0.30; Fee 2; FxOption -1 delta=0.30")
    assert r["positions"][0]["npv"] == pytest.approx(221458.790571, abs=0.00001)
    assert r["totals_by_currency"]["USD"] == 0
    assert r["totals_by_currency"]["EUR"] == r["positions"][1]["npv"]
    assert replay(r) == r
    from helixio_ai import follow

    assert follow(r, "risk")["positions"][0]["available"]
    stages = sdk.workflow("Native: FxOption 1 delta=0.30")
    assert stages[2].data["positions"][0]["available"]


def test_templates_on_different_dates_are_not_totalled_together():
    assert request("Native: BasketOption 1")["as_of"] == "2026-01-01"
    assert request("Example BasketOption")["as_of"] == "2026-01-01"
    assert request("Native: FxOption 1 delta=0.30")["as_of"] == "2026-11-02"
    mixed = sdk.diagnose("Native: BasketOption 1; FxOption 1 delta=0.30")
    assert mixed["status"] == "error" and "different valuation dates" in mixed["reason"]


@pytest.mark.parametrize(
    "bad",
    [
        "FxOption 1 delta=30",
        "FxOption 0",
        "FxOption 1 delta=0.2 delta=0.3",
        "CdoTranche 1 attach=0.05",
        "Repo 1 npv=30",
        "CurvePin 2",
        "Fee 1 amount=cap",
        "InterestRateCapFloor 1 kind=4",
    ],
)
def test_diagnostics(bad):
    assert sdk.diagnose("Native: " + bad)["status"] == "error"


def test_steps():
    events = sdk.workflow("Portfolio: " + BOOK)
    assert len({s.snapshot for s in events}) == 1
    assert [s.stage for s in events] == ["validated", "valuation", "risk", "explanation"]
    assert len({s.data["npv_usd"] for s in events[1:]}) == 1
    assert core.SHARED.get() is None
    assert sdk.ask("Price a swap").status == "needs_input"
    with pytest.raises(ToolError):
        sdk.workflow("price something")


def test_compare(monkeypatch):
    def stub(provider, model, usage):
        assert provider == "local" and model == "demo/model"
        return lambda t: parse(t) or ("clarify", {"missing": ["rate"]})

    monkeypatch.setattr("helixio_ai.providers.connect", stub)
    r = compare(["offline", "local/demo/model"])
    assert r["status"] == "passed"
    assert len(r["reports"]) == 2


def test_api():
    import asyncio

    pytest.importorskip("fastapi")
    import httpx

    from helixio_ai.api import app

    async def run():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            assert (await client.get("/products?q=repo")).json()
            assert (await client.get("/tools")).status_code == 200
            assert (await client.get("/openapi.json")).status_code == 200
            r = await client.post("/ask", json={"text": "Risk: " + BOOK})
            assert r.json() == request("Risk: " + BOOK)
            assert (await client.post("/workflow", json={"text": "??"})).status_code == 422
            assert (await client.post("/native", json={"positions": []})).status_code == 422
            assert (
                await client.post("/diagnose", json={"text": "Native: FxOption 1 delta=2"})
            ).json()["status"] == "error"
            async with client.stream(
                "POST", "/workflow", json={"text": "Portfolio: " + BOOK}
            ) as response:
                assert response.headers["content-type"].startswith("application/x-ndjson")
                assert [json.loads(line)["stage"] async for line in response.aiter_lines()] == [
                    "validated",
                    "valuation",
                    "risk",
                    "explanation",
                ]
            result = await client.post("/native", json=parse("Native: Fee 2")[1])
            assert result.json()["totals_by_currency"]["EUR"] < 0

    asyncio.run(run())


@pytest.mark.parametrize(
    "product,factory,expected",
    [
        ("FxExotic", "fx_digital", 8581700.810402),
        ("LatticeConvertible", "lattice_convertible", 106.752872),
        ("OvernightIndexedSwap", "USD-SOFR-OIS", 12308.904231),
    ],
)
def test_documented_payoff(product, factory, expected):
    result = request(f"Native: {product} 1; {product} -1")
    long, short = result["positions"]
    assert long["factory"] == factory
    assert long["currency"] == "USD"
    assert long["npv"] == pytest.approx(expected, abs=1e-6)
    assert short["npv"] == -long["npv"]
    assert result["totals_by_currency"] == {"USD": 0}
    assert replay(result) == result


def test_fresh_ois_matches_par_quote():
    result = request("Native: OvernightIndexedSwap 1 fixed_rate=0.03951")
    assert result["positions"][0]["npv"] == pytest.approx(0, abs=1e-8)


def test_bundled_templates(tmp_path, monkeypatch):
    from helixio_ai.catalog import verified

    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("HELIXIO_EXAMPLES", raising=False)
    for key, digest in core.INDEX.values():
        verified(key, digest)
    assert request("Example FxOption")["status"] == "demonstrated"
    assert request("Native: FxOption 1 delta=0.30")["positions"][0]["npv"] == pytest.approx(
        221458.790571
    )
