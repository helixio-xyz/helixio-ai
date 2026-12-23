"""Report whether this Python environment can run Helixio, using only the standard library."""

import argparse
import json
import os
import platform
import re
import subprocess
import sys
import sysconfig
from importlib import metadata
from pathlib import Path

from . import skill_manager

HELIXIO = ("helixio", "helixio-connect", "helixio-ai")
IMPORTS = {"helixio": "helixio", "helixio-connect": "helixio_connect", "pydantic": "pydantic"}
TIMEOUT = 30
# The child takes over this process's search path, then exits without running any teardown.
PROBE = """
import importlib, json, os, sys
sys.path[:] = json.loads(sys.argv[2])
try:
    importlib.import_module(sys.argv[1])
except BaseException:
    os._exit(3)
os._exit(0)
"""
REINSTALL = "Reinstall helixio-ai in this Python environment."
IMPORT_HINTS = {
    "import_failed": f"The package is installed but does not import. {REINSTALL}",
    "import_crashed": "Importing the package ended the Python process. Check that its wheel "
    f"matches this Python version and architecture. {REINSTALL}",
    "import_timeout": f"The import did not finish within {TIMEOUT} seconds. Run doctor again. "
    "If it repeats, reinstall helixio-ai in this Python environment.",
}
STAGES = {"dev": -4, "a": -3, "b": -2, "rc": -1, "": 0, "post": 1}


def finding(code, component, hint, *, blocking=True):
    return {"code": code, "component": component, "blocking": blocking, "hint": hint}


def version_key(text):
    """Order a plain PEP 440 version. Return None for a form this check does not cover."""
    match = re.fullmatch(r"(\d+(?:\.\d+)*)(?:\.?(dev|a|b|rc|post)(\d+))?(?:\+[\w.]+)?", text)
    if not match:
        return None
    release = [int(part) for part in match[1].split(".")]
    while len(release) > 1 and release[-1] == 0:
        release.pop()
    return release, STAGES[match[2] or ""], int(match[3] or 0)


def satisfies(version, specifiers):
    """Return None when a version or specifier is outside the supported forms."""
    current = version_key(version)
    results = []
    for clause in filter(None, (part.strip() for part in specifiers.split(","))):
        match = re.fullmatch(r"(==|!=|>=|<=|<|>)\s*(\S+)", clause)
        wanted = version_key(match[2]) if match else None
        if current is None or wanted is None:
            return None
        results.append(
            {
                "==": current == wanted,
                "!=": current != wanted,
                ">=": current >= wanted,
                "<=": current <= wanted,
                "<": current < wanted,
                ">": current > wanted,
            }[match[1]]
        )
    return all(results)


def installed(name):
    try:
        return metadata.version(name)
    except (metadata.PackageNotFoundError, KeyError):
        return None


def check_packages():
    """Compare installed versions with the requirements declared by the Helixio packages."""
    packages = {name: {"version": installed(name)} for name in HELIXIO}
    findings = []
    for owner in HELIXIO:
        if packages[owner]["version"] is None:
            continue
        info = metadata.distribution(owner)
        python = info.metadata.get("Requires-Python")
        if python and satisfies(platform.python_version(), python) is False:
            findings.append(
                finding("python_unsupported", owner, f"Use a Python version matching {python}.")
            )
        for requirement in info.requires or ():
            spec, _, marker = requirement.partition(";")
            if re.search(r"\bextra\s*==", marker):
                continue
            match = re.fullmatch(r"\s*([\w.-]+)\s*(?:\[[^\]]*\])?\s*\(?([^()]*)\)?\s*", spec)
            name = re.sub(r"[-_.]+", "-", match[1]).lower() if match else owner
            wanted = match[2].strip() if match else ""
            if not match or marker.strip():
                result = None
            else:
                version = packages.setdefault(name, {"version": installed(name)})["version"]
                if version is None:
                    continue  # Reported once below.
                result = satisfies(version, wanted)
            if result is None:
                findings.append(
                    finding(
                        "requirement_unchecked",
                        name,
                        f"Run python -m pip check to compare this requirement of {owner}.",
                        blocking=False,
                    )
                )
            elif not result:
                findings.append(
                    finding(
                        "version_conflict", name, f"{owner} requires {name}{wanted}. {REINSTALL}"
                    )
                )
    for name, package in packages.items():
        if package["version"] is None:
            findings.append(finding("package_missing", name, REINSTALL))
    return packages, findings


def probe(module):
    """Import a module in a separate process and return a finding code, or None on success."""
    command = [sys.executable, "-I", "-c", PROBE, module, json.dumps(sys.path)]
    quiet = subprocess.DEVNULL
    try:
        code = subprocess.run(
            command, stdin=quiet, stdout=quiet, stderr=quiet, timeout=TIMEOUT, check=False
        ).returncode
    except subprocess.TimeoutExpired:
        return "import_timeout"
    except OSError:
        return "import_failed"
    return {0: None, 3: "import_failed"}.get(code, "import_crashed")


def check_imports(packages):
    findings = []
    for name, module in IMPORTS.items():
        if packages.get(name, {}).get("version") and (code := probe(module)):
            findings.append(finding(code, name, IMPORT_HINTS[code]))
    # A failure above would repeat here, because this module imports the engine.
    if findings or not all(package["version"] for package in packages.values()):
        return findings
    if code := probe("helixio_ai.requests"):
        findings.append(finding(code, "helixio-ai", IMPORT_HINTS[code]))
    return findings


def check_bundle():
    names, findings = [], []
    checks = [(root.name, lambda root=root: skill_manager.bundled(root)) for root in _roots()]
    for name, check in [*checks, ("notices", skill_manager.notices)]:
        try:
            check()
        except (SystemExit, OSError, ValueError):
            findings.append(
                finding("skill_resources_invalid", name, f"Bundled files are damaged. {REINSTALL}")
            )
        else:
            if name != "notices":
                names.append(name)
    return names, findings


def _roots():
    return sorted(skill_manager.CHECKOUT, key=lambda root: root.name)


def installed_state(tool, root):
    """Compare one personal skill with the bundle without writing anything."""
    try:
        home = Path.home()
        folder = home / skill_manager.TARGETS[tool] / "skills" / root.name
        present = False
        for name in ("SKILL.md", skill_manager.STAMP):
            try:
                os.lstat(folder / name)
                present = True
            except FileNotFoundError:
                pass
        if not present:
            return "absent"
        skill_manager.plan("verify", tool, home, root)
    except skill_manager.Drift:
        return "drifted"
    except (SystemExit, OSError, ValueError, TypeError, AttributeError, RuntimeError):
        return "unreadable"
    return "verified"


def check_targets():
    targets, findings = {}, []
    for tool in sorted(skill_manager.TARGETS):
        states = {root.name: installed_state(tool, root) for root in _roots()}
        state = next(
            (s for s in ("unreadable", "drifted", "verified") if s in states.values()), "absent"
        )
        targets[tool] = {"state": state, "skills": states}
        command = f"Run helixio-ai skills verify --target {tool} for details."
        if state == "drifted":
            hint = f"Personal skills differ from this package or Python environment. {command}"
            findings.append(finding("skills_drifted", tool, hint, blocking=False))
        elif state == "unreadable":
            hint = f"Personal skills are linked, damaged or not readable. {command}"
            findings.append(finding("skills_unreadable", tool, hint, blocking=False))
    return targets, findings


def architecture():
    # On Windows the machine can differ from the interpreter's own architecture.
    if os.name == "nt":
        return sysconfig.get_platform().rpartition("-")[2]
    return platform.machine()


def report():
    packages, runtime = check_packages()
    runtime += check_imports(packages)
    bundled, resources = check_bundle()
    targets, personal = check_targets()
    findings = [*runtime, *resources, *personal]
    return {
        "schema_version": 1,
        "ready": not any(item["blocking"] for item in findings),
        "python": {"version": platform.python_version(), "architecture": architecture()},
        "packages": packages,
        "skills": {"bundled": bundled, "targets": targets},
        "capabilities": {
            "synthetic": not any(item["blocking"] for item in runtime),
            "mcp_dependency": installed("mcp") is not None,
            "bloomberg_dependency": installed("xbbg") is not None,
        },
        "findings": findings,
    }


def main(argv):
    parser = argparse.ArgumentParser(prog="helixio-ai doctor", description=__doc__)
    parser.add_argument("--json", action="store_true", required=True)
    parser.parse_args(argv)
    result = report()
    print(json.dumps(result, indent=2))
    return 0 if result["ready"] else 1
