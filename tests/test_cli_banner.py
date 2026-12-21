import json
import sys

import pytest

from helixio_ai import cli


@pytest.mark.parametrize("args", [[], ["-h"], ["--help"]])
def test_welcome(monkeypatch, capsys, args):
    monkeypatch.setattr(sys, "argv", ["helixio-ai", *args])
    with pytest.raises(SystemExit) as exit_info:
        cli.main()
    assert exit_info.value.code == 0
    output = capsys.readouterr().out
    assert output.startswith(cli.LOGO)
    assert "usage: helixio-ai" in output
    assert cli.LOGO.isascii()
    assert all(len(line) <= 80 for line in cli.LOGO.splitlines())


def test_tools_output_is_json(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["helixio-ai", "tools"])
    assert cli.main() == 0
    assert json.loads(capsys.readouterr().out)["tools"]
