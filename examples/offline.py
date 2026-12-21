"""Compare natural language and explicitly reviewed terms on the same market."""

import json

from helixio_ai import execute, request

swap = request("Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million")
forward = request("Buy EUR 1m forward at 1.11 USD per EUR on 2027-03-25")
assert forward == execute(
    "price_eurusd_forward",
    {"side": "buy", "amount_eur": 1_000_000, "usd_per_eur": 1.11, "value_date": "2027-03-25"},
)
print(json.dumps([swap, forward], indent=2, allow_nan=False))
