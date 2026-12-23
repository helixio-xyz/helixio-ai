"""Check skill discovery and a relocated export from an installed wheel, outside the checkout."""

import json
import os
import re
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path

import helixio_ai

PACKAGED = Path(helixio_ai.__file__).resolve().parent / "skills"
NAMES = ["helixio", "helixio-ai", "helixio-connect"]


def contents(folder):
    return {
        p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()
    }


def main():
    assert PACKAGED.is_dir(), "Run this with the Python of a wheel installation"
    with tempfile.TemporaryDirectory() as folder:
        home, work = Path(folder, "home").resolve(), Path(folder, "work").resolve()
        home.mkdir()
        work.mkdir()
        env = os.environ | {"HOME": str(home), "USERPROFILE": str(home)}

        def skills(*args):
            command = [sys.executable, "-m", "helixio_ai", "skills", *args]
            return subprocess.run(command, cwd=work, env=env, capture_output=True, check=True)

        listing = json.loads(skills("list", "--json").stdout)
        assert listing["schema_version"] == 1
        assert listing["package_version"] == version("helixio-ai")
        assert [skill["name"] for skill in listing["skills"]] == NAMES
        for name in NAMES:
            assert skills("show", name).stdout == (PACKAGED / name / "SKILL.md").read_bytes()
        skills("export", "--directory", "portable")
        moved = (work / "portable").rename(work / "moved")
        exported = contents(moved)
        assert exported == contents(PACKAGED)
        assert {"LICENSE.md", "NOTICE.txt"} < exported.keys()
        links = 0
        for name in NAMES:
            assert {f"{name}/SKILL.md", f"{name}/compatibility.toml"} < exported.keys()
            for path in (moved / name).rglob("*.md"):
                for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                    if not link.startswith(("https://", "#")):
                        target = (path.parent / link.split("#")[0]).resolve()
                        assert target.is_file() and target.is_relative_to(moved / name), link
                        links += 1
        assert links
        assert not any(sys.executable.encode() in body for body in exported.values())
        assert not list(home.iterdir()), "Discovery wrote to the home directory"
    print(f"Checked {len(exported)} exported files and {links} local references")


if __name__ == "__main__":
    main()
