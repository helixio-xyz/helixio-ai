"""Local, bounded file imports. No file paths are accepted from models."""

import csv
import hashlib
import io
from pathlib import Path
from zipfile import ZipFile

import helixio as h

from . import core as c
from .requests import parse


def _sheet(data):
    from openpyxl import load_workbook

    with ZipFile(io.BytesIO(data)) as archive:
        if sum(i.file_size for i in archive.infolist()) > 8_000_000:
            raise c.ToolError("Workbook too large")
    book = load_workbook(io.BytesIO(data), read_only=True, keep_links=False)
    try:
        if len(book.sheetnames) != 1:
            raise c.ToolError("Supply a single worksheet")
        sheet = book.active
        sheet.reset_dimensions()
        for row in sheet.iter_rows():
            if any(cell.data_type == "f" for cell in row):
                raise c.ToolError("Formulas are unsupported")
            yield [cell.value for cell in row]
    finally:
        book.close()


def _positions(rows):
    if next(rows, None) != ["request"]:
        raise c.ToolError("Expected one column headed request")
    terms = []
    for number, row in enumerate(rows, 2):
        if number > 21 or len(row) != 1 or not isinstance(row[0], str) or len(row[0]) > 2000:
            raise c.ToolError(f"Invalid row {number} or too many positions")
        item = parse(row[0])
        if not item or item[0] not in ("price_sofr_swap", "price_usd_bond", "price_eurusd_forward"):
            raise c.ToolError(f"Expected a complete position on row {number}")
        terms.append(item[1])
    return {"positions": terms}


def _fpml(data, party, value):
    xml = data.decode("utf-8-sig")
    if "<!DOCTYPE" in xml.upper() or "<!ENTITY" in xml.upper():
        raise c.ToolError("Unsupported XML declarations")
    try:
        book = h.Book.from_fpml([("synthetic.xml", xml)], party=party, strict=True).book
    except (ValueError, h.HelixError) as exc:
        raise c.ToolError("Rejected FpML document") from exc
    rows = []
    for key, instrument, quantity in book.trades():
        rows.append(
            {
                "id": key,
                "quantity": quantity,
                "needs": list(map(list, instrument.market_data_needs())),
            }
        )
    if not 1 <= len(rows) <= 20:
        raise c.ToolError("Expected 1 to 20 FpML positions")
    record = {
        "status": "imported",
        "version": h.__version__,
        "party": party,
        "positions": rows,
        "source_sha256": hashlib.sha256(data).hexdigest(),
    }

    if value:
        from importlib.metadata import version

        from helixio_connect import BloombergDummySource

        demand = list(dict.fromkeys((kind, key) for row in rows for kind, key in row["needs"]))
        if any(kind not in ("discount", "projection") for kind, _ in demand):
            raise c.ToolError("FpML valuation supports discount and projection curves only")
        try:
            market = (
                h.MarketContext(c.AS_OF)
                .with_data_source(BloombergDummySource(seed=42))
                .fetch(demand)
            )
            for row, (_, instrument, qty) in zip(rows, book.trades(), strict=True):
                currencies = set(instrument.cashflow_records(market).to_dict()["currency"])
                if len(currencies) != 1:
                    raise c.ToolError("Expected a single currency per FpML position")
                row.update(currency=currencies.pop(), npv=instrument.npv(market) * qty)
        except h.HelixError as exc:
            raise c.ToolError("FpML requires unavailable inputs or unsupported cash flows") from exc
        record.update(
            status="priced",
            as_of=c.AS_OF.isoformat(),
            synthetic=True,
            seed=42,
            connect_version=version("helixio-connect"),
        )
    record["audit"] = {"schema": 1, "sha256": c.fingerprint(record)}
    return record


def load_portfolio(path, party=None, value=False):
    file = Path(path)
    with file.open("rb") as stream:
        data = stream.read(1_000_001)
    if len(data) > 1_000_000:
        raise c.ToolError("File exceeds 1 MB")
    ext = file.suffix.lower()
    if ext in (".xml", ".fpml"):
        return _fpml(data, party, value)
    if party or value:
        raise c.ToolError("Party and Connect valuation apply only to FpML")
    if ext == ".json":
        args = c.decode(data.decode("utf-8-sig"))
    elif ext == ".csv":
        args = _positions(csv.reader(io.StringIO(data.decode("utf-8-sig")), strict=True))
    elif ext == ".xlsx":
        args = _positions(_sheet(data))
    else:
        raise c.ToolError("Expected CSV, XLSX, JSON or FpML")
    return c.execute("report_risk", args)
