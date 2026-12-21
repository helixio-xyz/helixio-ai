"""Manage Helixio user skills for Codex and Claude Code using only the standard library."""

import argparse
import hashlib
import json
import re
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
SKILLS = PACKAGE / "skills"
if not SKILLS.is_dir():
    SKILLS = PACKAGE.parent / "skills"
CHECKOUT = tuple(SKILLS / name for name in ("helixio", "helixio-connect", "helixio-ai"))
TARGETS = {"codex": ".agents", "claude": ".claude"}
STAMP = ".installed-files.json"


def files(folder):
    result = {}
    for path in folder.rglob("*"):
        if path.is_symlink() or path.is_junction():
            raise SystemExit(f"Unexpected link: {path}")
        if path.is_file():
            result[path.relative_to(folder).as_posix()] = path.read_bytes()
    return result


def validate(source, root):
    for name, body in source.items():
        if name.endswith(".md"):
            for link in re.findall(r"\]\(([^)]+)\)", body.decode()):
                if link.startswith(("https://", "#")):
                    continue
                path = (root / name).parent / link.split("#")[0]
                resolved = path.resolve()
                if (
                    not resolved.is_relative_to(root)
                    or resolved.relative_to(root).as_posix() not in source
                ):
                    raise SystemExit(f"Broken link in {name}: {link}")


def plan(action, target, home, root):
    source = files(root)
    if action != "remove":
        if "SKILL.md" not in source:
            raise SystemExit(f"Missing entry: {root / 'SKILL.md'}")
        validate(source, root)
    plans = []
    for tool, directory in TARGETS.items():
        if target not in ("both", tool):
            continue
        folder = home / directory / "skills" / root.name
        for part in (folder, folder.parent, folder.parent.parent):
            if part.is_symlink() or part.is_junction():
                raise SystemExit(f"Refusing linked destination: {part}")
            if part.exists() and not part.is_dir():
                raise SystemExit(f"Expected directory: {part}")
        current = files(folder)
        for name in source:
            path = folder / name
            if path.is_dir() or any(parent.is_file() for parent in path.parents):
                raise SystemExit(f"Conflicting destination: {path}")
        expected = source.copy()
        if action in ("install", "remove"):
            stamp = current.pop(STAMP, None)
            managed = json.loads(stamp) if stamp else {}
            for name in managed.keys() | (source.keys() if action == "install" else set()):
                if name in current and hashlib.sha256(current[name]).hexdigest() != managed.get(
                    name
                ):
                    raise SystemExit(f"Local change or unmanaged file: {folder / name}")
            current = {k: v for k, v in current.items() if k in managed}
            if action == "remove":
                expected = {}
                if stamp:
                    current[STAMP] = stamp
            else:
                hashes = {k: hashlib.sha256(v).hexdigest() for k, v in source.items()}
                expected[STAMP] = json.dumps(hashes, sort_keys=True).encode()
        elif action == "check":
            for name in sorted(current.keys() | expected.keys()):
                if current.get(name) != expected.get(name):
                    raise SystemExit(f"Skill drift: {folder / name}")
            continue
        plans.append((folder, current, expected))

    return plans


def sync(action, target, home, skill=None):
    roots = [root for root in CHECKOUT if skill is None or root.name == skill]
    if not roots:
        raise SystemExit(f"Unknown skill: {skill}")
    # Validate every selected destination before changing any of them.
    plans = [item for root in roots for item in plan(action, target, home, root)]
    for folder, current, expected in plans:
        for name in current.keys() - expected.keys():
            (folder / name).unlink()
        for name, content in expected.items():
            if current.get(name) != content:
                path = folder / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
        if action == "remove" and folder.is_dir():
            for directory in [*sorted(folder.rglob("*"), reverse=True), folder]:
                if directory.is_dir() and not any(directory.iterdir()):
                    directory.rmdir()
        print(action, folder)


def main(argv=None, *, checkout=None):
    parser = argparse.ArgumentParser(description=__doc__)
    actions = ["install", "remove"]
    if checkout is not None:
        actions.extend(["render", "check"])
    parser.add_argument("action", choices=actions)
    parser.add_argument("--target", choices=[*TARGETS, "both"], default="both")
    parser.add_argument(
        "--skill", choices=[root.name for root in CHECKOUT], help="Default: all three skills"
    )
    args = parser.parse_args(argv)
    base = checkout if args.action in ("render", "check") else Path.home()
    sync(args.action, args.target, base, args.skill)
