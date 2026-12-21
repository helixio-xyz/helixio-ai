"""Regenerate reviewed numeric defaults with the pinned native wheel and examples."""

import json
from pathlib import Path

from helixio_ai.native import INDEX, run_group

data = {}
for name in INDEX:
    try:
        row = run_group(name, [{"product": name, "terms": {}, "units": 1.0}])[0]
        data[name] = {k: v for k, v in row.items() if k in ("terms", "factory", "currency", "unit")}
        print(name, row.get("npv", row.get("value")), list(row["terms"]))
    except ValueError as exc:
        print("FAILED", exc)
if len(data) != len(INDEX):
    raise SystemExit(1)
Path("helixio_ai/registry.json").write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")
