"""Verify generated skill copies and personal installs in temporary directories."""

from pathlib import Path

import pytest

from helixio_ai import skill_manager as manager

ROOT = Path(__file__).resolve().parents[1]
sync = manager.sync
name = "helixio"


def test_targets_and_links(tmp_path):
    sync("render", "both", tmp_path)
    sync("check", "both", tmp_path)
    file = tmp_path / ".agents" / "skills" / name / "SKILL.md"
    file.write_text("stale")
    with pytest.raises(SystemExit, match="Skill drift"):
        sync("check", "both", tmp_path)
    file.unlink()
    with pytest.raises(SystemExit, match="SKILL.md"):
        sync("check", "both", tmp_path)
    with pytest.raises(SystemExit, match="Broken link"):
        manager.validate({"SKILL.md": b"[guide](gone.md)"}, manager.SKILLS / name)


@pytest.mark.parametrize("root", manager.CHECKOUT, ids=lambda p: p.name)
def test_compatibility(root):
    import tomllib
    from importlib.metadata import version

    if root.name == "helixio-connect":
        pytest.importorskip("helixio_connect")
    meta = tomllib.loads((root / "compatibility.toml").read_text())
    assert meta["revision"] >= 1 and meta["package"] == root.name
    assert "mismatch" in (root / "SKILL.md").read_text()
    assert (
        meta["python"]
        == tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["requires-python"]
    )
    assert meta["tested"] == version(root.name)
    assert meta["source"] == "v" + meta["tested"]
    assert meta["requires"] == "helixio" + (
        ">=" if root.name == "helixio-connect" else "=="
    ) + version("helixio")


@pytest.mark.parametrize("target", ["codex", "claude", "both"])
def test_personal_lifecycle(tmp_path, target):
    sync("install", target, tmp_path)
    sync("install", target, tmp_path)
    paths = [tmp_path / d / "skills" / name / "SKILL.md" for d in (".agents", ".claude")]
    entries = [p for p in paths if p.exists()]
    assert len(entries) == (2 if target == "both" else 1)
    entry = entries[-1]
    extra = entry.with_name("notes.txt")
    extra.touch()
    original = manager.files(entry.parent)["SKILL.md"]
    entry.write_text("local edit")
    for action in ("install", "remove"):
        with pytest.raises(SystemExit, match="SKILL.md"):
            sync(action, target, tmp_path)
    entry.write_bytes(original)
    entry.unlink()
    sync("install", target, tmp_path)
    assert entry.exists()
    sync("remove", target, tmp_path)
    assert not any(p.exists() for p in paths) and extra.exists()


@pytest.mark.parametrize("target", ["codex", "claude", "both"])
def test_personal_upgrade(tmp_path, monkeypatch, target):
    root = tmp_path / "source/helixio"
    root.mkdir(parents=True)
    entry = root / "SKILL.md"
    monkeypatch.setattr(manager, "CHECKOUT", (root,))
    other = tmp_path / ".agents/skills/other/SKILL.md"
    other.parent.mkdir(parents=True)
    other.write_text("keep")
    for content in (b"version one", b"version two"):
        entry.write_bytes(content)
        sync("install", target, tmp_path)
        for tool, directory in manager.TARGETS.items():
            folder = tmp_path / directory / "skills/helixio"
            if target in (tool, "both"):
                assert manager.files(folder)["SKILL.md"] == content
            else:
                assert not folder.exists()
    sync("remove", target, tmp_path)
    assert manager.files(tmp_path) == {
        "source/helixio/SKILL.md": b"version two",
        ".agents/skills/other/SKILL.md": b"keep",
    }


def test_linked_destination_stops_both_targets(tmp_path):
    (tmp_path / ".claude").symlink_to(tmp_path, target_is_directory=True)
    with pytest.raises(SystemExit, match="linked destination"):
        sync("install", "both", tmp_path)
    assert not (tmp_path / ".agents").exists()


@pytest.mark.parametrize("target", [".agents", ".claude"])
def test_installed_connect_walkthrough(tmp_path, monkeypatch, target):
    pytest.importorskip("helixio_connect")
    name = "helixio-connect"
    import re
    import socket
    import sys

    import helixio as hlx

    sync("install", "both", tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setitem(sys.modules, "xbbg", None)
    monkeypatch.setitem(sys.modules, "blpapi", None)
    monkeypatch.setattr(socket.socket, "connect", lambda *_: pytest.fail("network access"))
    installed = manager.files(tmp_path / target / "skills" / name)
    manager.validate(installed, manager.SKILLS / name)
    for path, body in installed.items():
        if not path.endswith(".md"):
            continue
        namespace = {"__name__": "__skill__"}
        try:
            for code in re.findall(r"```python\n(.*?)```", body.decode(), re.DOTALL):
                exec(compile(code, path, "exec"), namespace)  # noqa: S102 - offline skill examples
        finally:
            hlx.set_data_source(None)


def test_selection_and_legacy_upgrade(tmp_path):
    import hashlib
    import json

    # Both former installers stamped relative paths with SHA-256 hashes.
    for skill in ("helixio", "helixio-connect"):
        folder = tmp_path / ".agents/skills" / skill
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_bytes(b"old")
        (folder / manager.STAMP).write_text(
            json.dumps({"SKILL.md": hashlib.sha256(b"old").hexdigest()})
        )
    sync("install", "codex", tmp_path)
    for root in manager.CHECKOUT:
        dest = tmp_path / ".agents/skills" / root.name
        assert (dest / "SKILL.md").read_bytes() == manager.installed_entry(
            (root / "SKILL.md").read_bytes()
        )
    sync("remove", "codex", tmp_path, "helixio-connect")
    assert not (tmp_path / ".claude").exists()
    assert {p.name for p in (tmp_path / ".agents/skills").iterdir()} == {"helixio", "helixio-ai"}


def test_conflict_in_last_skill_writes_nothing(tmp_path):
    path = tmp_path / ".claude/skills/helixio-ai/SKILL.md"
    path.parent.mkdir(parents=True)
    path.write_text("personal guide")
    with pytest.raises(SystemExit, match="unmanaged file"):
        sync("install", "both", tmp_path)
    assert manager.files(tmp_path) == {".claude/skills/helixio-ai/SKILL.md": b"personal guide"}


def test_checkout_installer_without_dependencies(tmp_path):
    import os
    import subprocess
    import sys

    command = [sys.executable, "-IS", str(ROOT / "skills/manage.py")]
    for action in ("install", "remove"):
        subprocess.run(
            [*command, action, "--target", "claude", "--skill", "helixio-ai"],
            env={**os.environ, "HOME": str(tmp_path), "USERPROFILE": str(tmp_path)},
            cwd=tmp_path,
            check=True,
        )
        assert (tmp_path / ".claude/skills/helixio-ai/SKILL.md").exists() == (action == "install")


def test_verify_personal_environment(tmp_path, monkeypatch, capsys):
    python = str(tmp_path / "My Python" / "python.exe")
    monkeypatch.setattr(manager.sys, "executable", python)
    sync("install", "claude", tmp_path)
    output = capsys.readouterr().out
    assert "Restart" in output and "synthetic" in output and "$helixio" not in output
    for root in manager.CHECKOUT:
        assert "/" + root.name in output
        entry = tmp_path / ".claude/skills" / root.name / "SKILL.md"
        assert python in entry.read_text(encoding="utf-8")
    entry.with_name("notes.txt").touch()
    sync("verify", "claude", tmp_path)
    monkeypatch.setattr(manager.sys, "executable", "different")
    with pytest.raises(SystemExit, match="Skill drift"):
        sync("verify", "claude", tmp_path)
    monkeypatch.setattr(manager.sys, "executable", python)
    entry.unlink()
    with pytest.raises(SystemExit, match="Skill drift"):
        sync("verify", "claude", tmp_path)
    assert not entry.exists()
