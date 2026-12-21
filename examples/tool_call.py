"""A deterministic stand-in for a model demonstrates the review boundary."""

from helixio_ai import ToolError, request

prompt = "Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million"
terms = {"side": "receiver", "notional_usd": 10_000_000, "tenor": "5Y", "fixed_percent": 4}


def simulated_model(_text):
    return "price_sofr_swap", terms


verified = request(prompt, simulated_model)
assert verified == request(prompt)
print(verified["status"], verified["npv_usd"])

proposal = request("Five years receiving 4% fixed against USD SOFR on USD 10m", simulated_model)
assert proposal["status"] == "needs_confirmation" and "npv_usd" not in proposal
print(proposal)

try:
    request(prompt, lambda _: ("price_sofr_swap", terms | {"fixed_percent": 0.04}))
except ToolError as error:
    print("Rejected:", error)
else:
    raise AssertionError("Expected a percent conversion error")
