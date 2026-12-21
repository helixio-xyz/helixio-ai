"""Run the installer from a checkout without loading Helixio or its dependencies."""

import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    manager = runpy.run_path(str(ROOT / "helixio_ai/skill_manager.py"))
    manager["main"](checkout=ROOT)
