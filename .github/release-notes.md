# Helixio AI

Open source · Apache 2.0

## Helixio AI 0.3.2

This release updates the bundled assistant skills for bond pricing and portfolio risk.

- If a calculation needs a clean bond price and the user omits it, the assistant assumes 100.0 per 100 face and discloses the assumption. Requested market quotes and computed prices retain their own basis.
- For a general risk request, the assistant selects DV01 and bucketed risk for bonds and interest rate swaps, and CS01 for credit default swaps and CDS indices. Explicit measures take priority.
- Price-only results can stand alone without sensitivities or a full bond price breakdown.

Run `helixio-ai skills install` again after upgrading to update personal skills.

## Install

Use Python 3.12 or later. The package installs Helixio 0.2.0 and Helixio Connect 0.3.0.

```sh
python -m pip install helixio-ai==0.3.2
helixio-ai ask "Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million"
```

To add the skills for both assistants, run `helixio-ai skills install`. Claude Code picks them up in the current session, with `/reload-skills` as the fallback. Restart Codex.

## Coverage and limitations

- Browse 60 templates with `helixio-ai products`. These cover all 59 registered product types and the MarketBond helper.
- For native templates, set `HELIXIO_EXAMPLES` to the absolute path of [the Helixio v0.2.0 Python examples](https://github.com/helixio-xyz/helixio/tree/v0.2.0/examples/python).
- Templates expose selected terms. Available risk measures and cash flows vary by product.
- The CLI and MCP tools use synthetic markets. For an internal market data API or Bloomberg Terminal, use Helixio Connect in Python.

Pin the version and verify results independently. APIs may change between releases.
