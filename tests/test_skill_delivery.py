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
    assert "synthetic" in output and "$helixio" not in output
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


@pytest.mark.parametrize("target", ["codex", "claude", "both"])
def test_install_guidance_per_client(tmp_path, capsys, target):
    sync("install", target, tmp_path)
    output = capsys.readouterr().out
    assert ("Restart Codex" in output) == (target != "claude")
    assert ("current Claude Code session" in output) == (target != "codex")
    assert ("/reload-skills" in output) == (target != "codex")
    assert output.lower().count("restart") == (target != "claude")


def run_cli(home, *args):
    import os
    import subprocess
    import sys

    env = os.environ | {"HOME": str(home), "USERPROFILE": str(home)}
    command = [sys.executable, "-m", "helixio_ai", "skills", *args]
    return subprocess.run(command, cwd=home, env=env, capture_output=True, check=False)


def test_list_and_show_leave_home_empty(tmp_path):
    import json
    import tomllib

    result = run_cli(tmp_path, "list", "--json")
    assert result.returncode == 0 and result.stderr == b""
    listing = json.loads(result.stdout.decode("utf-8"))
    assert set(listing) == {"schema_version", "package_version", "skills"}
    assert listing["schema_version"] == 1
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    assert listing["package_version"] == project["version"]
    assert [s["name"] for s in listing["skills"]] == ["helixio", "helixio-ai", "helixio-connect"]
    for skill in listing["skills"]:
        entry = (manager.SKILLS / skill["name"] / "SKILL.md").read_bytes()
        assert skill["description"]
        assert f"\ndescription: {skill['description']}\n" in entry.decode()
        shown = run_cli(tmp_path, "show", skill["name"])
        assert shown.returncode == 0 and shown.stdout == entry
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("name", ["missing", "../helixio", "helixio/../helixio-ai", "/etc", ""])
def test_show_rejects_other_names(tmp_path, name):
    result = run_cli(tmp_path, "show", name)
    assert result.returncode != 0 and result.stdout == b"" and b"invalid choice" in result.stderr


@pytest.mark.parametrize("front", ["name: x", "description:", "description: >", 'description: "x"'])
def test_unreadable_description_is_an_error(front):
    with pytest.raises(SystemExit, match="description"):
        manager.description("x", f"---\n{front}\n---\ndescription: body text\n".encode())


def exported_files():
    expected = {name: (manager.SKILLS / name).read_bytes() for name in manager.NOTICES}
    for root in manager.CHECKOUT:
        expected |= {f"{root.name}/{k}": v for k, v in manager.files(root).items()}
    return expected


def test_export_can_move(tmp_path):
    import sys

    result = run_cli(tmp_path, "export", "--directory", "portable")
    assert result.returncode == 0, result.stderr
    assert [p.name for p in tmp_path.iterdir()] == ["portable"]
    moved = (tmp_path / "portable").rename(tmp_path / "moved").resolve()
    content = manager.files(moved)
    assert content == exported_files()
    for root in manager.CHECKOUT:
        manager.validate(manager.files(moved / root.name), moved / root.name)
    assert not any(sys.executable.encode() in body for body in content.values())


@pytest.mark.parametrize("kind", ["file", "empty", "directory", "link", "dangling"])
def test_export_never_replaces(tmp_path, kind):
    target = tmp_path / "out"
    elsewhere = tmp_path / "elsewhere"
    if kind == "file":
        target.write_text("keep")
    elif kind in ("empty", "directory"):
        target.mkdir()
        if kind == "directory":
            (target / "keep.txt").write_text("keep")
    else:
        if kind == "link":
            elsewhere.mkdir()
        target.symlink_to(elsewhere, target_is_directory=True)
    before = sorted(tmp_path.rglob("*"))
    with pytest.raises(SystemExit, match="already exists"):
        manager.export(target)
    assert sorted(tmp_path.rglob("*")) == before
    if kind == "file":
        assert target.read_text() == "keep"


@pytest.mark.parametrize("path", [".", "..", "missing/out"])
def test_export_needs_a_new_name_in_an_existing_parent(tmp_path, monkeypatch, path):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit):
        manager.export(path)
    assert not list(tmp_path.iterdir())


def test_export_under_linked_parents(tmp_path):
    import tempfile

    real = tmp_path / "real"
    real.mkdir()
    (tmp_path / "linked").symlink_to(real, target_is_directory=True)
    assert manager.export(tmp_path / "linked/out") == real.resolve() / "out"
    assert manager.files(real / "out") == exported_files()
    # The default temporary directory is behind a link on macOS.
    with tempfile.TemporaryDirectory() as folder:
        target = manager.export(Path(folder) / "out")
        assert manager.files(target) == exported_files()


@pytest.mark.parametrize("rival", ["finished", "empty"])
def test_export_collision_keeps_the_winner(tmp_path, monkeypatch, rival):
    target = tmp_path / "out"
    publish = manager.publish

    def lose(tree, destination):
        destination.mkdir()
        if rival == "finished":
            (destination / "winner.txt").write_text("keep")
        publish(tree, destination)

    monkeypatch.setattr(manager, "publish", lose)
    with pytest.raises(SystemExit, match="already exists"):
        manager.export(target)
    assert [p.name for p in tmp_path.iterdir()] == ["out"]
    assert [p.name for p in target.iterdir()] == (["winner.txt"] if rival == "finished" else [])


def test_concurrent_exports_have_one_winner(tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    def attempt(_):
        try:
            return manager.export(tmp_path / "out")
        except SystemExit as exc:
            assert "already exists" in str(exc)

    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(attempt, range(8)))
    assert len([r for r in results if r]) == 1
    assert [p.name for p in tmp_path.iterdir()] == ["out"]
    assert manager.files(tmp_path / "out") == exported_files()


@pytest.mark.parametrize(
    "problem", ["reference", "entry", "compatibility", "notice", "link", "linked root"]
)
def test_export_rejects_a_damaged_bundle(tmp_path, monkeypatch, problem):
    import shutil

    skills = tmp_path / "skills"
    for root in manager.CHECKOUT:
        shutil.copytree(root, skills / root.name)
    for notice in manager.NOTICES:
        shutil.copy(manager.SKILLS / notice, skills)
    last = skills / "helixio-connect"
    if problem == "reference":
        (last / "references/setup.md").unlink()
    elif problem == "entry":
        (last / "SKILL.md").unlink()
    elif problem == "compatibility":
        (last / "compatibility.toml").unlink()
    elif problem == "notice":
        (skills / "NOTICE.txt").unlink()
    elif problem == "link":
        (last / "extra").symlink_to(tmp_path, target_is_directory=True)
    else:
        last.rename(tmp_path / "moved")
        last.symlink_to(tmp_path / "moved", target_is_directory=True)
    monkeypatch.setattr(manager, "SKILLS", skills)
    monkeypatch.setattr(manager, "CHECKOUT", tuple(skills / r.name for r in manager.CHECKOUT))
    out = tmp_path / "work"
    out.mkdir()
    with pytest.raises(SystemExit, match="Broken link|Missing|Unexpected link"):
        manager.export(out / "out")
    assert not list(out.iterdir())


def test_failed_write_leaves_nothing(tmp_path, monkeypatch):
    def full(*_):
        raise OSError(28, "No space left on device")

    monkeypatch.setattr(Path, "write_bytes", full)
    with pytest.raises(SystemExit, match="No space left"):
        manager.export(tmp_path / "out")
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("target", ["codex", "claude"])
def test_export_ignores_personal_edits(tmp_path, target):
    sync("install", target, tmp_path)
    entry = tmp_path / manager.TARGETS[target] / "skills" / name / "SKILL.md"
    entry.write_text("personal edit")
    exported = manager.export(tmp_path / "out")
    assert manager.files(exported) == exported_files()
    assert entry.read_text() == "personal edit"
    with pytest.raises(SystemExit, match="Local change"):
        sync("verify", target, tmp_path)


def test_release_versions_match():
    import re
    import tomllib

    version = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    meta = tomllib.loads((manager.SKILLS / "helixio-ai/compatibility.toml").read_text())
    assert (meta["tested"], meta["source"]) == (version, f"v{version}")
    api = (ROOT / "helixio_ai/api.py").read_text()
    assert re.findall(r'version="([^"]+)"', api) == [version]
    entry = (manager.SKILLS / "helixio-ai/SKILL.md").read_text()
    assert set(re.findall(r"helixio-ai/blob/v([^/]+)/", entry)) == {version}
    notes = (ROOT / ".github/release-notes.md").read_text()
    assert f"## Helixio AI {version}\n" in notes and f"helixio-ai=={version}\n" in notes
