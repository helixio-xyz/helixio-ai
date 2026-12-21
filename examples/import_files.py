"""Generate temporary Excel and FpML files from synthetic inputs and verify imports."""

import csv
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from openpyxl import Workbook

from helixio_ai.catalog import MARKET_DIGEST, verified
from helixio_ai.imports import load_portfolio

source = Path(os.environ.get("HELIXIO_EXAMPLES", "../helixio/examples/python")).resolve()
with tempfile.TemporaryDirectory() as folder:
    dest = Path(folder)
    workbook = Workbook()
    with Path("examples/book.csv").open() as stream:
        for row in csv.reader(stream):
            workbook.active.append(row)
    workbook.save(dest / "book.xlsx")
    assert (
        load_portfolio(dest / "book.xlsx")
        == load_portfolio("examples/book.json")
        == load_portfolio("examples/book.csv")
    )
    (dest / "market.py").write_bytes(verified(source / "market/__init__.py", MARKET_DIGEST))
    (dest / "example.py").write_bytes(
        verified(
            source / "workflows/book_trades_from_fpml.py",
            "098eff290c9cc4d4aef71481a890145851bda8c05d2ed74090dc0571657d6cd8",
        )
    )
    subprocess.run(
        [
            sys.executable,
            "-I",
            "-c",
            "import sys,runpy,pathlib; sys.path.insert(0,'.'); pathlib.Path('swap.xml').write_text(runpy.run_path('example.py')['CONFIRMATION'])",
        ],
        cwd=dest,
        check=True,
        capture_output=True,
    )
    own = load_portfolio(dest / "swap.xml", value=True)
    other = load_portfolio(dest / "swap.xml", party="EXCPTYBANK0000000002", value=True)
    assert own["positions"][0]["currency"] == "EUR"
    assert abs(own["positions"][0]["npv"] + other["positions"][0]["npv"]) < 1e-6
    print("CSV, Excel and JSON agree. Both FpML sides reconcile.")
