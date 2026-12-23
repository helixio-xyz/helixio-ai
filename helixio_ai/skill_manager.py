"""Read, export and install the bundled Helixio skills using only the standard library."""

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
SKILLS = PACKAGE / "skills"
if not SKILLS.is_dir():
    SKILLS = PACKAGE.parent / "skills"
CHECKOUT = tuple(SKILLS / name for name in ("helixio", "helixio-connect", "helixio-ai"))
TARGETS = {"codex": ".agents", "claude": ".claude"}
STAMP = ".installed-files.json"
NOTICES = ("LICENSE.md", "NOTICE.txt")
READERS = ("list", "show", "export")


class Drift(SystemExit):
    """An installed file differs from the bundled skill or its recorded interpreter."""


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


def bundled(root):
    """Return the validated original files of one bundled skill."""
    if root.is_symlink() or root.is_junction():
        raise SystemExit(f"Unexpected link: {root}")
    source = files(root)
    for name in ("SKILL.md", "compatibility.toml"):
        if name not in source:
            raise SystemExit(f"Missing bundled file: {root / name}")
    validate(source, root)
    return source


def description(name, body):
    front = body.decode().replace("\r\n", "\n").partition("\n---\n")[0]
    match = re.search(r"^description: (?![\"'|>])(\S.*)$", front, re.MULTILINE)
    if not match:
        raise SystemExit(f"Missing single-line description: {name}")
    return match[1].strip()


def package_version():
    if SKILLS.parent == PACKAGE:
        from importlib.metadata import version

        return version("helixio-ai")
    import tomllib

    # In a checkout the skills belong to the source tree, not to an installed release.
    return tomllib.loads((SKILLS.parent / "pyproject.toml").read_text())["project"]["version"]


def catalogue():
    return {
        "schema_version": 1,
        "package_version": package_version(),
        "skills": [
            {"name": root.name, "description": description(root.name, bundled(root)["SKILL.md"])}
            for root in sorted(CHECKOUT, key=lambda root: root.name)
        ],
    }


def notices():
    result = {}
    for name in NOTICES:
        path = SKILLS / name
        if path.is_symlink() or path.is_junction() or not path.is_file():
            raise SystemExit(f"Missing bundled file: {path}")
        result[name] = path.read_bytes()
    return result


def export(directory):
    """Copy the bundled skills and notices to a new directory and return its path."""
    content = {
        f"{root.name}/{name}": body for root in CHECKOUT for name, body in bundled(root).items()
    }
    content |= notices()
    requested = Path(directory)
    if requested.name in ("", "..") or os.path.lexists(requested):
        raise SystemExit(f"Destination already exists: {requested}")
    try:
        # System temporary directories can sit behind a link, as /tmp does on macOS.
        target = requested.parent.resolve(strict=True) / requested.name
        staging = Path(tempfile.mkdtemp(prefix=".helixio-export-", dir=target.parent))
    except OSError as exc:
        raise SystemExit(f"Cannot write to {requested.parent}: {exc.strerror}") from None
    try:
        # A child directory keeps normal permissions. mkdtemp restricts its own to the user.
        tree = staging / "skills"
        for name, body in content.items():
            path = tree / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body)
        publish(tree, target)
    except OSError as exc:
        raise SystemExit(f"Export failed: {exc.strerror}") from None
    finally:
        shutil.rmtree(staging, ignore_errors=True)
    return target


def publish(tree, target):
    """Move a finished tree to an absent target without replacing another writer's result."""
    try:
        if os.name == "nt":
            tree.rename(target)  # Windows refuses an existing target.
            return
        # POSIX rename replaces an empty directory, so claim the name first.
        target.mkdir()
    except FileExistsError:
        raise SystemExit(f"Destination already exists: {target}") from None
    try:
        tree.rename(target)
    except OSError:
        # Remove the claim only. rmdir leaves a directory that holds any files.
        try:
            target.rmdir()
        except OSError:
            pass
        raise


def installed_entry(body):
    # Keep the virtual environment's executable path even when it is a symlink.
    text = body.decode().replace("\r\n", "\n")
    front, marker, rest = text.partition("\n---\n")
    if not marker:
        return body
    instruction = (
        f"\nUse the installing Python executable `{sys.executable}` for every Python command. "
        "Pass the path as a single executable argument. For `helixio-ai`, run that "
        "interpreter with `-m helixio_ai`. If missing, ask to reinstall the skills "
        "from the intended environment.\n"
    )
    return (front + marker + instruction + rest).encode()


def plan(action, target, home, root):
    source = files(root)
    if action != "remove":
        if "SKILL.md" not in source:
            raise SystemExit(f"Missing entry: {root / 'SKILL.md'}")
        validate(source, root)
        if action in ("install", "verify"):
            source["SKILL.md"] = installed_entry(source["SKILL.md"])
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
        if action in ("install", "remove", "verify"):
            stamp = current.pop(STAMP, None)
            managed = json.loads(stamp) if stamp else {}
            for name in managed.keys() | (source.keys() if action == "install" else set()):
                if name in current and hashlib.sha256(current[name]).hexdigest() != managed.get(
                    name
                ):
                    raise Drift(f"Local change or unmanaged file: {folder / name}")
            current = {k: v for k, v in current.items() if k in managed}
            if stamp:
                current[STAMP] = stamp
            if action == "remove":
                expected = {}
            else:
                hashes = {k: hashlib.sha256(v).hexdigest() for k, v in source.items()}
                expected[STAMP] = json.dumps(hashes, sort_keys=True).encode()
        if action in ("check", "verify"):
            for name in sorted(current.keys() | expected.keys()):
                if current.get(name) != expected.get(name):
                    hint = ". Run skills install again." if action == "verify" else ""
                    raise Drift(f"Skill drift: {folder / name}{hint}")
            if action == "check":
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
        if action == "verify":
            print("verified", folder)
            continue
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
    if action == "install":
        print("Python:", sys.executable)
        for tool, prefix, guidance in (
            ("codex", "$", "Restart Codex and choose a skill."),
            (
                "claude",
                "/",
                (
                    "The skills are available in the current Claude Code session. "
                    "If they do not appear, run /reload-skills."
                ),
            ),
        ):
            if target in ("both", tool):
                print(tool, " ".join(prefix + root.name for root in roots))
                print(guidance)
        print('Try "Price a 5Y USD SOFR swap receiving 4% on USD 10 million using synthetic data."')
        options = f" --skill {skill}" if skill else ""
        print(f"Check with helixio-ai skills verify --target {target}{options}")


def read(argv):
    parser = argparse.ArgumentParser(description="Read the bundled skills without installing them")
    actions = parser.add_subparsers(dest="action", required=True)
    listing = actions.add_parser("list", help="List the bundled skills")
    listing.add_argument("--json", action="store_true", required=True)
    show = actions.add_parser("show", help="Print one bundled SKILL.md")
    show.add_argument("name", choices=sorted(root.name for root in CHECKOUT))
    portable = actions.add_parser("export", help="Copy all skills to a new directory")
    portable.add_argument("--directory", required=True, help="Must not exist yet")
    args = parser.parse_args(argv)
    if args.action == "export":
        print("exported", export(args.directory))
        return
    if args.action == "list":
        body = (json.dumps(catalogue(), ensure_ascii=False, indent=2) + "\n").encode()
    else:
        body = bundled(SKILLS / args.name)["SKILL.md"]
    # Write bytes so that Windows keeps UTF-8 and the original line endings.
    sys.stdout.buffer.write(body)
    sys.stdout.buffer.flush()


def main(argv=None, *, checkout=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] in READERS:
        return read(argv)
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Without installing: list --json, show NAME or export --directory DIR.",
    )
    actions = ["install", "verify", "remove"]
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
