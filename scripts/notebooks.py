"""Execute every notebook in memory using the active Python environment."""

from pathlib import Path

import nbformat
from nbclient import NotebookClient

for path in sorted(Path("examples").glob("*.ipynb")):
    notebook = nbformat.read(path, as_version=4)
    NotebookClient(notebook, kernel_name="python3", timeout=120).execute()
    print("Passed", path)
