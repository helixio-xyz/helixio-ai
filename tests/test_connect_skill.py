"""The agent skill, executed rather than proofread.

`skills/helixio-connect/SKILL.md` is what an AI assistant reads before
it sets a data source, so a renamed call there is a wrong program somewhere
else. Every `python` block runs, in order and in one namespace, from the
temporary directory on synthetic data, with no Terminal and
no Bloomberg library. A snippet that needs a Terminal is fenced `text`, so it
is shown and never run.
"""

import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "helixio-connect" / "SKILL.md"
FENCE = re.compile(r"```python\n(.*?)```", re.DOTALL)


def text() -> str:
    return "\n".join(p.read_text(encoding="utf-8") for p in sorted(SKILL.parent.rglob("*.md")))


def test_the_skill_states_its_name_and_when_to_use_it():
    front = re.match(r"---\n(.*?)\n---\n", text(), re.DOTALL)
    assert front, "SKILL.md no longer opens with its frontmatter"
    fields = dict(line.split(": ", 1) for line in front.group(1).splitlines())
    assert fields.get("name") == "helixio-connect"
    assert "Use when" in fields.get("description", "")


def test_the_skill_holds_no_copy_of_the_ticker_tables():
    """Tickers are read from the mapping; the skill names a handful as examples."""
    tickers = re.findall(r"\b[A-Z0-9]+ (?:Curncy|Index|Comdty|Govt|Corp)\b", text())
    assert len(set(tickers)) <= 6, f"the skill restates tickers: {sorted(set(tickers))}"


def test_every_block_of_the_skill_runs_without_a_terminal(monkeypatch, tmp_path):
    pytest.importorskip("helixio_connect")
    import socket

    monkeypatch.chdir(tmp_path)
    monkeypatch.setitem(sys.modules, "xbbg", None)
    monkeypatch.setitem(sys.modules, "blpapi", None)

    def offline(*args, **kwargs):
        raise AssertionError("Unexpected network access")

    monkeypatch.setattr(socket.socket, "connect", offline)
    blocks = FENCE.findall(text())
    assert len(blocks) >= 3, f"only {len(blocks)} python blocks; the skill shows what it says"
    import helixio as hlx

    namespace: dict = {"__name__": "__skill__"}
    try:
        for position, block in enumerate(blocks, 1):
            exec(compile(block, f"SKILL.md#{position}", "exec"), namespace)  # noqa: S102
    finally:
        hlx.set_data_source(None)
    assert namespace["carry"].bp("total") is not None
    dv01 = namespace["desk"].report([hlx.risk.rates.DV01]).where(measure="DV01").one("value")
    assert abs(abs(dv01) - 10_000) < 0.01
    from helixio_connect import BloombergDummySource, Mapping

    assert isinstance(namespace["source"], BloombergDummySource)
    assert namespace["source"].cache.provider == "bloomberg-dummy"

    assert namespace["fetched"].complete and namespace["fetched"].issues == ()
    assert set(namespace["available"]) == {r.key for r in Mapping.load().answerable_recipes()}
    assert namespace["gaps"]["key"] == ["ABC/DEF"]


def test_the_skill_describes_the_refusal_connect_raises():
    """The names the skill gives for an incomplete curve are the ones raised."""
    connect = pytest.importorskip("helixio_connect")
    import datetime as dt

    import helixio as hlx

    day = dt.date(2026, 11, 17)
    fake = connect.synthetic_transport(day)
    del fake._history[("USOSFR5 Curncy", "PX_LAST")]
    source = connect.BloombergSource(transport=fake)
    with pytest.raises(hlx.SourceError) as caught:
        hlx.MarketContext(day).with_data_source(source).fetch([("discount", "USD")])
    assert isinstance(caught.value.__cause__, connect.IncompleteMarketData)
    omitted = caught.value.__cause__.report.omitted
    assert [issue.key for issue in omitted] == ["USD-SOFR-OIS:5Y"]
    accepted = connect.BloombergSource(transport=fake, incomplete="warn")
    hlx.MarketContext(day).with_data_source(accepted).fetch([("discount", "USD")])
    assert accepted.last_report.omitted == omitted and accepted.last_report.substituted == ()
    for name in ("IncompleteMarketData", "report.omitted", 'incomplete="warn"', "substituted"):
        assert name in text()


def test_history_notice_precedes_live_instructions():
    intro = text().split("\nfrom helixio_connect import BloombergSource", 1)[0]
    assert "daily, monthly" in intro and "Bloomberg Support" in intro
    assert "grants no permission" in " ".join(intro.split()) and "redistribution" in intro
    assert "If a real close is unavailable" in intro
    assert "grants no permission to copy it to another machine" in " ".join(intro.split())
    assert "public contributions" in intro
