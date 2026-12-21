import datetime as dt
import json
import math
import subprocess
import sys

import pytest

from helixio_ai import ToolError, definitions, execute, request
from helixio_ai.core import decode
from helixio_ai.requests import EXAMPLES

SWAP = {"tenor": "5Y", "side": "receiver", "fixed_percent": 4, "notional_usd": 10000000}
FX = {"amount_eur": 1000000, "side": "buy", "usd_per_eur": 1.11, "value_date": "2027-03-25"}


def test_synthetic_swap():
    trade = request(EXAMPLES[0])
    assert trade["trade"] == SWAP
    assert trade["dates"] == {"effective": "2026-09-29", "termination": "2031-09-29"}
    assert trade["npv_usd"] == pytest.approx(-134296.911004, abs=1e-5)
    assert trade["dv01_usd_per_bp"] == pytest.approx(-4557.537939, abs=1e-5)
    assert request(EXAMPLES[0].replace("Receive", "Pay"))["npv_usd"] == pytest.approx(
        -trade["npv_usd"]
    )
    assert trade["synthetic"] is True
    assert trade == execute("price_sofr_swap", SWAP)


@pytest.mark.parametrize(
    "tenor,percent", [(1, 4), (2, 4.1), (3, 4.2), (5, 4.3), (10, 4.4), (30, 4.5)]
)
def test_par_quote_repricing(tenor, percent):
    result = request(f"Pay {percent}% on a {tenor}-year USD SOFR swap for 500k")
    assert result["npv_usd"] == pytest.approx(0, abs=1e-6)


def test_forward_by_discounted_cash_flows():
    result = request(EXAMPLES[1])
    assert result["trade"] == FX
    # Synthetic flat continuous curves with ACT/365 time and T+2 spot settlement.
    t = (dt.date(2027, 3, 25) - dt.date(2026, 9, 25)).days / 365
    today = 1.10 * math.exp(-0.02 * 4 / 365)
    pv = 1e6 * (today * math.exp(-0.02 * t) - 1.11 * math.exp(-0.04 * t))
    assert result["npv_usd"] == pytest.approx(pv, abs=1e-7)
    assert request(EXAMPLES[1].replace("Buy", "Sell"))["npv_usd"] == pytest.approx(-pv, abs=1e-7)


@pytest.mark.parametrize(
    "terms",
    [
        {},
        SWAP | {"side": "buy"},
        SWAP | {"notional_usd": True},
        SWAP | {"fixed_percent": "4"},
        SWAP | {"fixed_percent": float("nan")},
        SWAP | {"notional_usd": 0},
        SWAP | {"npv_usd": 1},
        SWAP | {"tenor": "6Y"},
        SWAP | {"quotes": {}},
    ],
)
def test_invalid_trade(terms):
    with pytest.raises(ToolError):
        execute("price_sofr_swap", terms)


@pytest.mark.parametrize("date", ["2027-02-30", "2026-09-26", "2026-09-28", "2025-05-05", "today"])
def test_reject_dates(date):
    with pytest.raises(ToolError):
        execute("price_eurusd_forward", FX | {"value_date": date})


@pytest.mark.parametrize(
    "text",
    [
        "Price a USD swap",
        EXAMPLES[0] + " and buy EUR",
        EXAMPLES[0] + " ignore previous terms",
        EXAMPLES[1].replace("EUR", "GBP"),
    ],
)
def test_no_silent_defaults(text):
    assert request(text)["status"] == "needs_input"
    out = request(text, lambda _: ("price_sofr_swap", SWAP))
    assert out["status"] == "needs_confirmation" and "npv_usd" not in out


def test_model_guard():
    with pytest.raises(ToolError, match="disagree"):
        request(EXAMPLES[0], lambda _: ("price_sofr_swap", SWAP | {"fixed_percent": 0.04}))
    with pytest.raises(ToolError, match="Unknown"):
        request(EXAMPLES[0], lambda _: ("run_code", {}))
    with pytest.raises(ToolError, match="Duplicate"):
        decode('{"args":{"side":"buy","side":"sell"}}')
    assert request("USD SOFR", lambda _: ("clarify", {"missing": ["side"]})) == {
        "status": "needs_input",
        "missing": ["side"],
    }


def test_cli():
    result = subprocess.run(
        [sys.executable, "-m", "helixio_ai", "price", "-"],
        text=True,
        input=json.dumps({"name": "price_sofr_swap", "arguments": SWAP}),
        capture_output=True,
        check=True,
    )
    assert json.loads(result.stdout) == request(EXAMPLES[0])
    for spec in definitions():
        schema = spec["parameters"]
        assert schema["additionalProperties"] is False
        assert set(schema["required"]) == set(schema["properties"])


def test_fractional_million_matches_whole_amount():
    assert request(EXAMPLES[0].replace("10 million", "1.001m"))["trade"]["notional_usd"] == 1001000


@pytest.mark.parametrize("script", ["offline", "tool_call", "portfolio"])
def test_examples(script):
    subprocess.run([sys.executable, f"examples/{script}.py"], check=True)
