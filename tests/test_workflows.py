import csv
import json
import os
import subprocess
import sys
from pathlib import Path

import helixio as h
import pytest

from helixio_ai import ToolError, follow, replay, request
from helixio_ai.catalog import discover
from helixio_ai.core import REGISTRY, fingerprint
from helixio_ai.evaluation import BOOK, CASES, evaluate
from helixio_ai.imports import load_portfolio
from helixio_ai.requests import EXAMPLES, parse


def test_connect(monkeypatch):
    connect = pytest.importorskip("helixio_connect")
    text = "USD history 3 days ending 2026-09-21"
    r = request(text)
    assert [s["date"] for s in r["snapshots"]] == ["2026-09-21", "2026-09-18", "2026-09-17"]
    assert replay(r) == r
    first = r["snapshots"][0]["nodes"][0]
    assert follow(r, "node 2026-09-21 " + first["date"])["node"] == first

    def missing(*args, **kwargs):
        raise ValueError("missing")

    monkeypatch.setattr(connect, "BloombergDummySource", missing)
    with pytest.raises(ToolError, match="Missing Connect USD"):
        request(text)


def test_explain_and_follow():
    r = request("Portfolio: " + BOOK)
    explained = follow(r, "explain")
    assert explained == request("Explain: " + BOOK)
    for p in explained["positions"]:
        assert sum(f["pv_usd"] for f in p["cashflows"]) == pytest.approx(p["npv_usd"], abs=1e-6)
        for f in p["cashflows"]:
            assert f["signed_amount"] * f["discount_factor"] * f["fx_today_usd"] == pytest.approx(
                f["pv_usd"]
            )
    assert follow(r, "risk") == request("Risk: " + BOOK)
    assert follow(r, "repeat") == r
    with pytest.raises(ToolError):
        follow(r, "run script")


@pytest.mark.parametrize("action", ["parallel +1bp", "twist -10bp", "fx +2%"])
def test_scenarios(action):
    base = request("Portfolio: " + BOOK)
    r = follow(base, action)
    assert r == request(action + ": " + BOOK)
    assert r["change_usd"] == r["shocked_npv_usd"] - base["npv_usd"]
    assert r["change_usd"] != 0
    quotes = r["shocked_market"]["sofr_par_decimal"]
    if action.startswith("parallel"):
        assert r["change_usd"] == pytest.approx(
            follow(base, "risk")["par_dv01_usd_per_bp"], rel=0.001
        )
    elif action.startswith("twist"):
        assert quotes["1Y"] == pytest.approx(0.041) and quotes["30Y"] == pytest.approx(0.044)
    else:
        assert r["shocked_market"]["spot_usd_per_eur"] == pytest.approx(1.122)
        assert r["change_usd"] > 0


def test_volatility():
    assert request("FX call vol +1 point")["change_usd"] > 0
    assert request("FX call vol -1 point")["change_usd"] < 0
    assert request("FX call vol 0 points")["change_usd"] == 0


@pytest.mark.parametrize(
    "text",
    [
        "USD history 11 days ending 2026-09-25",
        "USD history 1 day ending 2026-09-26",
        "FX call vol -10 points",
        "fx +1%: " + EXAMPLES[0],
        "parallel 51bp: " + BOOK,
    ],
)
def test_limits(text):
    with pytest.raises(ToolError):
        request(text)


def test_replay_guard():
    r = request(EXAMPLES[0])
    r["npv_usd"] = 1
    with pytest.raises(ToolError, match="digest"):
        replay(r)
    r.pop("audit")
    r["audit"] = {"schema": 1, "sha256": fingerprint(r)}
    with pytest.raises(ToolError, match="differs"):
        replay(r)


def test_imports(tmp_path):
    xl = pytest.importorskip("openpyxl")
    expected = request("Risk: " + BOOK)
    for ext in ["csv", "json"]:
        assert load_portfolio("examples/book." + ext) == expected
    book = xl.Workbook()
    with Path("examples/book.csv").open() as stream:
        for row in csv.reader(stream):
            book.active.append(row)
    path = tmp_path / "book.xlsx"
    book.save(path)
    assert load_portfolio(path) == expected
    book.active["A2"] = "=1+1"
    book.save(path)
    with pytest.raises(ToolError, match="Formulas"):
        load_portfolio(path)


@pytest.mark.parametrize(
    "ext,data",
    [
        ("csv", "request\nnot a position"),
        ("csv", "request,request\na,b"),
        ("json", '{"positions":[],"positions":[]}'),
        ("xml", "<!DOCTYPE x>"),
        ("fpml", "<broken>"),
    ],
)
def test_bad_file(tmp_path, ext, data):
    path = tmp_path / ("bad." + ext)
    path.write_text(data)
    with pytest.raises(ToolError):
        load_portfolio(path)


def test_evaluation():
    assert evaluate()["status"] == "passed"
    usage = []

    def model(text):
        usage.append((100, 50))
        return parse(text) or ("clarify", {"missing": ["rate"]})

    r = evaluate(model, usage, 1, 2)
    assert r["estimated_usd"] == pytest.approx(len(CASES) * 200 / 1e6)
    assert r["npv_accuracy"] == r["extraction_accuracy"] == 1
    failed = evaluate(lambda _: ("clarify", {"missing": ["rate"]}))
    assert failed["status"] == "failed" and failed["estimated_usd"] is None
    assert failed["npv_accuracy"] == 0


def test_registry(monkeypatch, tmp_path):
    names = {entry["product"] for entry in discover()}
    assert names == {str(kind) for kind in h.products.ProductKind.members()} | {"MarketBond"}
    assert names == set(REGISTRY)
    monkeypatch.setenv("HELIXIO_EXAMPLES", str(tmp_path))
    (tmp_path / "market").mkdir()
    (tmp_path / "market/__init__.py").write_text("raise RuntimeError")
    with pytest.raises(ToolError, match="revision"):
        request("Example FxOption")
    assert request("Example ../../file")["status"] == "needs_input"


@pytest.mark.skipif("HELIXIO_EXAMPLES" not in os.environ, reason="requires pinned core examples")
@pytest.mark.parametrize("entry", discover(), ids=lambda e: e["product"])
def test_demo(entry):
    r = request("Example " + entry["product"])
    assert r["output"] and r["example"] == entry["example"]
    assert replay(r) == r


def test_cli_replay(tmp_path):
    def run(*args):
        return json.loads(subprocess.check_output([sys.executable, "-m", "helixio_ai", *args]))

    path = tmp_path / "record.json"
    r = run("import", "examples/book.csv")
    path.write_text(json.dumps(r))
    assert run("replay", path) == r
    assert run("follow", path, "explain") == follow(r, "explain")


@pytest.mark.skipif("HELIXIO_EXAMPLES" not in os.environ, reason="requires pinned core examples")
def test_fpml_example():
    pytest.importorskip("helixio_connect")
    pytest.importorskip("openpyxl")
    subprocess.run([sys.executable, "examples/import_files.py"], check=True)
