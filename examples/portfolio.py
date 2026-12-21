"""Bootstrap the SOFR curve, value a bond and reconcile a mixed portfolio."""

import json
from math import isclose

from helixio_ai import request

curve = request("Build the synthetic USD SOFR curve")
assert curve["status"] == "built"
assert all(abs(n["par_residual_usd_per_million"]) < 1e-6 for n in curve["nodes"])

swap = "Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million"
fx = "Buy EUR 1m forward at 1.11 USD per EUR on 2027-03-25"
bond = "4.5% USD fixed bond issued 2025-05-15 due 2035-05-15 face USD 1m"
standalone = request(bond)
book = f"{swap}; {fx}; {bond}"
valuation = request("Portfolio: " + book)
risk = request("Risk: " + book)
assert valuation["npv_usd"] == risk["npv_usd"]
assert isclose(standalone["npv_usd"], risk["positions"][2]["npv_usd"])
assert isclose(sum(risk["sofr_buckets_usd_per_bp"].values()), risk["par_dv01_usd_per_bp"])
print(
    json.dumps({"curve": curve, "bond": standalone, "valuation": valuation, "risk": risk}, indent=2)
)
