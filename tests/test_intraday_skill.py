"""The intraday guide must work on a build without the calls and on one with them."""

import re
from pathlib import Path

from helixio import risk

GUIDE = Path(__file__).resolve().parents[1] / "skills/helixio/references/intraday.md"


def test_the_guide_reports_what_the_installed_build_can_do(capsys):
    text = GUIDE.read_text(encoding="utf-8")
    assert "need Helixio 0.2.2 or later" in text
    namespace: dict = {"__name__": "__skill__"}
    for block in re.findall(r"```python\n(.*?)```", text, re.DOTALL):
        exec(compile(block, GUIDE.name, "exec"), namespace)  # noqa: S102
    present = hasattr(risk, "explain_intraday_pnl")
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == f"intraday P&L available: {present}"
    assert lines[1:] == (
        ["1775.00 USDC", "3500.00 before expiry, 2300.00 through settlement"] if present else []
    )
