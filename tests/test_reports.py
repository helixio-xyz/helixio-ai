import datetime as dt
import math

import pytest

from helixio_ai import ToolError, core, execute, request
from helixio_ai.requests import EXAMPLES, parse

SWAP, FX, BOND, CURVE = EXAMPLES
BOOK = f"{SWAP}; {FX}; {BOND}"


def test_bond_cashflows_and_accrual():
    value = request(BOND)
    m, _ = core._sofr()
    dates = [
        dt.date(y, month, 15)
        for y in range(2026, 2036)
        for month in (5, 11)
        if core.AS_OF < dt.date(y, month, 15) <= dt.date(2035, 5, 15)
    ]
    pv = sum(22500 * m.discount_factor("USD", d) for d in dates) + 1e6 * m.discount_factor(
        "USD", dates[-1]
    )
    assert value["npv_usd"] == pytest.approx(pv, abs=1e-7)
    assert value["accrued_per_100"] == pytest.approx(2.25 * 133 / 184)
    assert value["clean_per_100"] + value["accrued_per_100"] == pytest.approx(pv / 10000)
    half = request(BOND.replace("1m", "500k"))
    assert half["npv_usd"] == pytest.approx(pv / 2)
    assert half["clean_per_100"] == pytest.approx(value["clean_per_100"])


def test_curve_nodes():
    result = request(CURVE)
    assert result["status"] == "built"
    assert [n["tenor"] for n in result["nodes"]] == list(core.TENORS)
    for node in result["nodes"]:
        t = (dt.date.fromisoformat(node["date"]) - core.AS_OF).days / 365
        assert math.exp(-node["zero_rate_decimal"] * t) == pytest.approx(
            node["discount_factor"], abs=1e-12
        )
        assert abs(node["par_residual_usd_per_million"]) < 1e-6


def test_book():
    risk = request("Risk: " + BOOK)
    book = request("Portfolio: " + BOOK)
    assert risk["npv_usd"] == book["npv_usd"] == pytest.approx(889812.529857, abs=1e-5)
    assert risk["dv01_usd_per_bp"] == pytest.approx(-5235.706921, abs=1e-5)
    for i, position in enumerate(risk["positions"]):
        assert position["id"] == str(i + 1)
        assert position["npv_usd"] == book["positions"][i]["npv_usd"]
        assert sum(position["sofr_buckets_usd_per_bp"].values()) == pytest.approx(
            position["par_dv01_usd_per_bp"]
        )
    for tenor, bucket in risk["sofr_buckets_usd_per_bp"].items():
        assert sum(p["sofr_buckets_usd_per_bp"][tenor] for p in risk["positions"]) == pytest.approx(
            bucket, abs=1e-7
        )
    assert risk["positions"][1]["npv_usd"] != request(FX)["npv_usd"]
    assert risk["positions"][1]["npv_usd"] == request("Portfolio: " + FX)["npv_usd"]


def test_risk_by_recalibrating_each_quote(monkeypatch):
    risk = request("Risk: " + BOOK)
    original = core.QUOTES
    for i, tenor in enumerate(core.TENORS):

        def pv(change, i=i):
            quotes = list(original)
            quotes[i] += change
            monkeypatch.setattr(core, "QUOTES", tuple(quotes))
            return request("Portfolio: " + BOOK)["npv_usd"]

        sensitivity = (pv(1e-6) - pv(-1e-6)) * 50
        assert risk["sofr_buckets_usd_per_bp"][tenor] == pytest.approx(sensitivity, abs=0.01)


def test_offsetting_positions():
    risk = request("Risk: " + SWAP + "; " + SWAP.replace("Receive", "Pay"))
    for metric in ["npv_usd", "dv01_usd_per_bp", "par_dv01_usd_per_bp"]:
        assert risk[metric] == pytest.approx(0, abs=1e-7)


@pytest.mark.parametrize("text", [BOND, CURVE, "Portfolio: " + BOOK, "Risk: " + BOOK])
def test_model_terms(text):
    assert request(text, lambda _: parse(text)) == request(text)
    with pytest.raises(ToolError):
        request(text, lambda _: parse(SWAP))


@pytest.mark.parametrize(
    "text",
    [
        BOND.replace("2025", "2027"),
        BOND.replace("2035", "2025"),
        BOND.replace("05-15", "02-30"),
        "Risk: " + BOOK.replace("2027-03-25", "2026-09-28"),
    ],
)
def test_invalid_dates(text):
    with pytest.raises(ToolError):
        request(text)


def test_partial_or_malformed_books():
    assert request("Risk: " + SWAP + "; bond")["status"] == "needs_input"
    terms = parse(BOND)[1]
    for positions in [[], [terms] * 21, [terms | {"npv_usd": 10}], [terms, {}]]:
        with pytest.raises(ToolError):
            execute("price_portfolio", {"positions": positions})
    with pytest.raises(ToolError):
        request(
            "Portfolio: " + BOOK, lambda _: parse("Portfolio: " + BOND + "; " + SWAP + "; " + FX)
        )
