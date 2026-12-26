# Helixio AI

Open source · Apache 2.0

## Helixio AI 0.3.4

This release moves to Helixio 0.2.3 and teaches the assistant skills about perpetual funding and cash.

- The `helixio` skill works out a funding rate from rules you state, accrues the funding of a linear perpetual, and replays a position's events into cash, size and entry price. It asks for the rates, prices and events it needs and does not estimate them.
- Margin is not calculated, and results have not been compared with an exchange's settlement records. See the [Helixio release notes](https://github.com/helixio-xyz/helixio/releases/tag/v0.2.3).

Run `helixio-ai skills install` again after upgrading to update personal skills.

## Install

Use Python 3.12 or later. The package installs Helixio 0.2.3 and Helixio Connect 0.3.0.

```sh
python -m pip install helixio-ai==0.3.4
helixio-ai ask "Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million"
```

To add the skills for both assistants, run `helixio-ai skills install`. Claude Code picks them up in the current session, with `/reload-skills` as the fallback. Restart Codex.

## Coverage and limitations

- Browse 60 templates with `helixio-ai products`. These cover all 59 registered product types and the MarketBond helper.
- For native templates, set `HELIXIO_EXAMPLES` to the absolute path of [the Helixio v0.2.3 Python examples](https://github.com/helixio-xyz/helixio/tree/v0.2.3/examples/python).
- Templates expose selected terms. Available risk measures and cash flows vary by product.
- The CLI and MCP tools use synthetic markets. For an internal market data API or Bloomberg Terminal, use Helixio Connect in Python.

Pin the version and verify results independently. APIs may change between releases.
