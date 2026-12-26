"""Run only the pinned, synthetic HelixIO examples in an isolated interpreter."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from .core import INDEX, MARKET_DIGEST, REGISTRY, ToolError

REVISION = "a622830ef3a7b38d1bd6100cc54eb2302bef4f1b"


def discover(query=""):
    words = query.lower().split()
    return [
        {
            "product": name,
            "example": row[0],
            "mode": "native_template",
            **json.loads(json.dumps(REGISTRY[name])),
        }
        for name, row in INDEX.items()
        if all(word in f"{name} {row[0]} {REGISTRY[name]['factory']}".lower() for word in words)
    ]


def verified(key, digest):
    override = os.environ.get("HELIXIO_EXAMPLES")
    if override:
        path = Path(override) / (key + ".py")
    else:
        path = Path(__file__).with_name("templates") / (key + ".py.txt")
    try:
        source = path.read_bytes()
    except OSError as exc:
        raise ToolError(
            f"Missing template {path}. Reinstall helixio-ai or check HELIXIO_EXAMPLES"
        ) from exc
    if hashlib.sha256(source).hexdigest() != digest:
        raise ToolError("Example revision mismatch. Use HelixIO " + REVISION)
    return source


def demonstrate(product):
    if product not in INDEX:
        raise ToolError("Unknown example")
    key, digest = INDEX[product]
    with tempfile.TemporaryDirectory() as folder:
        dest = Path(folder)
        (dest / "market.py").write_bytes(verified("market/__init__", MARKET_DIGEST))
        (dest / "example.py").write_bytes(verified(key, digest))
        run = subprocess.run(
            [
                sys.executable,
                "-I",
                "-c",
                "import sys,runpy; sys.path.insert(0,'.'); runpy.run_path('example.py')",
            ],
            cwd=folder,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        if run.returncode:
            raise ToolError("Pinned HelixIO example failed: " + key)
    return {
        "status": "demonstrated",
        "as_of": "2026-11-02",
        "revision": REVISION,
        "example": key,
        "product": product,
        "source_sha256": digest,
        "market_sha256": MARKET_DIGEST,
        "output": run.stdout,
    }
