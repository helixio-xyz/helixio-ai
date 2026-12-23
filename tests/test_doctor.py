"""Check the environment report against healthy, broken and personal skill fixtures."""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from helixio_ai import doctor
from helixio_ai import skill_manager as manager

ROOT = Path(__file__).resolve().parents[1]
CONSOLE = "import sys; from helixio_ai.cli import main; sys.exit(main())"
ENTRIES = {"module": ["-m", "helixio_ai"], "console": ["-c", CONSOLE]}
NAMES = ["helixio", "helixio-ai", "helixio-connect"]


@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    folder = tmp_path / "home"
    folder.mkdir()
    monkeypatch.setattr(Path, "home", lambda: folder)
    return folder


def run(home, *args, entry="module", path=None, **extra):
    env = os.environ | {"HOME": str(home), "USERPROFILE": str(home)} | extra
    if path:
        env["PYTHONPATH"] = str(path)
    command = [sys.executable, *ENTRIES[entry], *args]
    return subprocess.run(
        command, cwd=home, env=env, capture_output=True, text=True, check=False, timeout=100
    )


def codes(report):
    return [(f["code"], f["component"], f["blocking"]) for f in report["findings"]]


def snapshot(folder):
    return {
        str(p.relative_to(folder)): (p.lstat().st_mtime_ns, p.read_bytes() if p.is_file() else None)
        for p in folder.rglob("*")
    }


def metadata_stub(folder, name, version, *requires):
    info = folder / f"{name.replace('-', '_')}-{version}.dist-info"
    info.mkdir(parents=True)
    lines = [f"Name: {name}", f"Version: {version}", *(f"Requires-Dist: {r}" for r in requires)]
    (info / "METADATA").write_text("Metadata-Version: 2.1\n" + "\n".join(lines) + "\n")


@pytest.mark.parametrize("entry", ENTRIES)
def test_healthy_report(home, entry):
    result = run(home, "doctor", "--json", entry=entry)
    assert result.returncode == 0 and result.stderr == ""
    report = json.loads(result.stdout)
    assert set(report) == {
        "schema_version",
        "ready",
        "python",
        "packages",
        "skills",
        "capabilities",
        "findings",
    }
    assert report["schema_version"] == 1 and report["ready"] is True
    assert report["findings"] == [] and report["capabilities"]["synthetic"] is True
    assert report["python"]["version"].startswith("3.") and report["python"]["architecture"]
    assert {*NAMES, "pydantic"} == set(report["packages"])
    assert all(package["version"] for package in report["packages"].values())
    assert report["skills"]["bundled"] == NAMES
    absent = {"state": "absent", "skills": dict.fromkeys(NAMES, "absent")}
    assert report["skills"]["targets"] == {"claude": absent, "codex": absent}
    assert not list(home.iterdir())


@pytest.mark.parametrize("entry", ENTRIES)
@pytest.mark.parametrize(
    ("body", "code"),
    [
        ("raise ImportError('/private/engine token-123')", "import_failed"),
        ("print('noise', flush=True); import os; os._exit(7)", "import_crashed"),
    ],
)
def test_broken_engine(tmp_path, home, entry, body, code):
    stub = tmp_path / "stub/helixio"
    stub.mkdir(parents=True)
    (stub / "__init__.py").write_text(body)
    result = run(home, "doctor", "--json", entry=entry, path=stub.parent)
    assert result.returncode == 1 and result.stderr == ""
    report = json.loads(result.stdout)
    assert report["ready"] is False and report["capabilities"]["synthetic"] is False
    assert (code, "helixio", True) in codes(report)
    assert all(f["hint"] for f in report["findings"])
    assert "token-123" not in result.stdout and str(tmp_path) not in result.stdout
    # The bundled skills stay readable without the engine too.
    assert run(home, "skills", "list", "--json", entry=entry, path=stub.parent).returncode == 0


def test_slow_import_is_bounded(tmp_path, monkeypatch):
    (tmp_path / "slow_module.py").write_text("import time; time.sleep(60)")
    monkeypatch.syspath_prepend(tmp_path)
    monkeypatch.setattr(doctor, "TIMEOUT", 1)
    assert doctor.probe("slow_module") == "import_timeout"


def test_missing_package(monkeypatch):
    original = doctor.installed
    monkeypatch.setattr(doctor, "installed", lambda n: None if n == "helixio" else original(n))
    report = doctor.report()
    assert codes(report) == [("package_missing", "helixio", True)]
    assert report["packages"]["helixio"] == {"version": None} and not report["ready"]


def test_version_conflict(tmp_path, home):
    metadata_stub(tmp_path / "old", "helixio", "0.1.0")
    result = run(home, "doctor", "--json", path=tmp_path / "old")
    report = json.loads(result.stdout)
    assert result.returncode == 1 and not report["ready"]
    assert report["packages"]["helixio"]["version"] == "0.1.0"
    assert set(codes(report)) == {("version_conflict", "helixio", True)}
    assert "helixio-ai requires helixio==" in " ".join(f["hint"] for f in report["findings"])


def test_unsupported_requirement_is_advisory(tmp_path, home):
    from importlib.metadata import version

    current = version("helixio")
    metadata_stub(tmp_path / "x", "helixio", current, "pydantic~=2.0", 'tzdata; os_name == "nt"')
    result = run(home, "doctor", "--json", path=tmp_path / "x")
    report = json.loads(result.stdout)
    assert result.returncode == 0 and report["ready"]
    assert codes(report) == [
        ("requirement_unchecked", "pydantic", False),
        ("requirement_unchecked", "tzdata", False),
    ]


@pytest.mark.parametrize(
    ("version", "specifiers", "expected"),
    [
        ("0.2.0", "==0.2.0", True),
        ("0.2", "==0.2.0", True),
        ("0.2.0+local.1", "==0.2.0", True),
        ("0.2.0rc1", "==0.2.0", False),
        ("0.2.0rc1", ">=0.2.0", False),
        ("0.2.0.post1", ">=0.2.0", True),
        ("0.10.0", ">=0.9", True),
        ("2.12.5", ">=2.10,<3", True),
        ("3.0", "<3,>=2.10", False),
        ("2.9.1", "!=2.9.1", False),
        ("1.0", "", True),
        ("1.0", "~=1.0", None),
        ("1.0", "==1.*", None),
        ("1.0rc1.dev2", ">=1", None),
    ],
)
def test_version_rules(version, specifiers, expected):
    assert doctor.satisfies(version, specifiers) is expected


@pytest.mark.parametrize("damage", ["reference", "entry", "notice"])
def test_damaged_bundle_blocks(tmp_path, monkeypatch, damage):
    import shutil

    skills = tmp_path / "skills"
    shutil.copytree(manager.SKILLS, skills)
    file, component = {
        "reference": ("helixio-connect/references/setup.md", "helixio-connect"),
        "entry": ("helixio/SKILL.md", "helixio"),
        "notice": ("NOTICE.txt", "notices"),
    }[damage]
    (skills / file).unlink()
    monkeypatch.setattr(manager, "SKILLS", skills)
    monkeypatch.setattr(manager, "CHECKOUT", tuple(skills / name for name in NAMES))
    monkeypatch.setattr(doctor, "probe", lambda _: None)
    report = doctor.report()
    assert codes(report) == [("skill_resources_invalid", component, True)]
    assert not report["ready"] and report["capabilities"]["synthetic"]
    assert report["skills"]["bundled"] == [n for n in NAMES if n != component]


@pytest.mark.parametrize("target", ["claude", "codex"])
@pytest.mark.parametrize(
    ("change", "state"),
    [
        ("none", "verified"),
        ("one skill", "verified"),
        ("leftover note", "absent"),
        ("edit", "drifted"),
        ("interpreter", "drifted"),
        ("deleted entry", "drifted"),
        ("unmanaged", "drifted"),
        ("bad manifest", "unreadable"),
        ("odd manifest", "unreadable"),
        ("linked", "unreadable"),
        ("permissions", "unreadable"),
    ],
)
def test_personal_states(home, monkeypatch, target, change, state):
    folder = home / manager.TARGETS[target] / "skills/helixio"
    entry, stamp = folder / "SKILL.md", folder / manager.STAMP
    if change == "permissions" and (os.name == "nt" or os.geteuid() == 0):
        pytest.skip("File modes do not restrict this user")
    if change not in ("leftover note", "unmanaged"):
        manager.sync("install", target, home, "helixio" if change == "one skill" else None)
    else:
        folder.mkdir(parents=True)
        (folder / ("notes.txt" if change == "leftover note" else "SKILL.md")).write_text("mine")
    if change == "edit":
        entry.write_text("personal edit")
    elif change == "interpreter":
        monkeypatch.setattr(manager.sys, "executable", "/other/python")
        monkeypatch.setattr(doctor, "probe", lambda _: None)
    elif change == "deleted entry":
        entry.unlink()
    elif change == "bad manifest":
        stamp.write_text("{")
    elif change == "odd manifest":
        stamp.write_text("[1]")
    elif change == "linked":
        (folder / "extra").symlink_to(home)
    monkeypatch.setattr(doctor, "probe", lambda _: None)
    before = snapshot(home)
    if change == "permissions":
        entry.chmod(0)
    try:
        report = doctor.report()
    finally:
        if change == "permissions":
            entry.chmod(0o644)
    assert snapshot(home) == before
    targets = report["skills"]["targets"]
    assert targets[target]["state"] == targets[target]["skills"]["helixio"] == state
    assert targets["codex" if target == "claude" else "claude"]["state"] == "absent"
    if change == "one skill":
        assert targets[target]["skills"]["helixio-ai"] == "absent"
    assert report["ready"]
    expected = {"drifted": "skills_drifted", "unreadable": "skills_unreadable"}.get(state)
    assert codes(report) == ([(expected, target, False)] if expected else [])
    if expected:
        assert f"skills verify --target {target}" in report["findings"][0]["hint"]
    assert str(home) not in json.dumps(report) and "/other/python" not in json.dumps(report)


@pytest.mark.parametrize("present", [True, False])
def test_optional_dependencies_are_presence_only(tmp_path, monkeypatch, present):
    import socket

    stubs = tmp_path / "optional"
    stubs.mkdir()
    for module in ("xbbg", "blpapi", "mcp"):
        (stubs / f"{module}.py").write_text(f"open({str(tmp_path / 'imported')!r}, 'w').close()")
    monkeypatch.syspath_prepend(stubs)
    original = doctor.installed
    optional = {"mcp": "1.12.0", "xbbg": "1.0.0"}
    monkeypatch.setattr(
        doctor,
        "installed",
        lambda n: (optional[n] if present else None) if n in optional else original(n),
    )
    # Block the network in this process and in each import check.
    monkeypatch.setattr(socket.socket, "connect", lambda *_: pytest.fail("network access"))
    monkeypatch.setattr(socket, "getaddrinfo", lambda *_, **__: pytest.fail("network access"))
    block = "import os, socket\nsocket.socket.connect = lambda *a: os._exit(9)\n"
    block += "socket.getaddrinfo = lambda *a, **k: os._exit(9)\n"
    monkeypatch.setattr(doctor, "PROBE", block + doctor.PROBE)
    secrets = {"OPENAI_API_KEY": "sk-fake-1", "ANTHROPIC_API_KEY": "sk-fake-2", "BLP_TOKEN": "t0p"}
    for key, value in secrets.items():
        monkeypatch.setenv(key, value)
    report = doctor.report()
    assert report["ready"] and report["findings"] == []
    assert report["capabilities"] == {
        "synthetic": True,
        "mcp_dependency": present,
        "bloomberg_dependency": present,
    }
    output = json.dumps(report)
    private = [*secrets, *secrets.values(), str(tmp_path), str(ROOT), sys.executable, sys.prefix]
    assert not [text for text in private if text in output]
    assert not (tmp_path / "imported").exists()


def test_installed_reads_optional_metadata(tmp_path, monkeypatch):
    metadata_stub(tmp_path, "xbbg", "1.2.3")
    monkeypatch.syspath_prepend(tmp_path)
    assert doctor.installed("xbbg") == "1.2.3"
    assert doctor.installed("not-a-real-package") is None


def test_documented_examples_match_the_report(monkeypatch):
    monkeypatch.setattr(doctor, "probe", lambda _: "import_failed")
    actual = doctor.report()
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    report, problem = [json.loads(b) for b in re.findall(r"```json\n(.*?)```", text, re.DOTALL)]

    def shape(value):
        return {k: shape(v) for k, v in value.items()} if isinstance(value, dict) else type(value)

    assert shape(report) == shape(actual)
    assert problem == actual["findings"][0]
    source = (ROOT / "helixio_ai/doctor.py").read_text(encoding="utf-8")
    for code in re.findall(r'(?:finding\(\s*|^    )"([a-z]+_[a-z_]+)"', source, re.MULTILINE):
        assert f"`{code}`" in text, code


def test_lazy_exports():
    import helixio_ai

    assert all(getattr(helixio_ai, name) for name in helixio_ai.__all__)
    with pytest.raises(AttributeError):
        _ = helixio_ai.missing
