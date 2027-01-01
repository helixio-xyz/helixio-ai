# Helixio AI

Open source · Apache 2.0

## Helixio AI 0.4.0

This release moves to Helixio 0.3.0 and Helixio Connect 0.4.0.

- **Faster curves and risk.** Helixio 0.3.0 solves SOFR curves in about 30% less time than 0.2.3.
- **Basket options.** A new `BasketOption` template prices an option on two assets. Its market has an earlier date than the others, so price it on its own.
- **More in the skills.** The `helixio` skill now points to account margin, liquidation, option packages, listed volatility surfaces, exercise probabilities, and CVA and DVA. Perpetuals can also be inverse or quanto.
- **Your own quotes.** The `helixio-connect` skill covers pricing from a CSV file, pandas or polars, and reports quotes that have stopped updating.

## Before you upgrade

- **Saved state does not load.** Rebuild markets and books saved with Helixio 0.2.3.
- **Missing inflation prints are refused.** A product that needs a published print your fixings lack now raises an error. It used to return a price.
- **Custom API tokens.** Connect no longer follows a redirect to another host, port or scheme when you use a token. Set the base URL to the final address.

See the [Helixio release notes](https://github.com/helixio-xyz/helixio/releases/tag/v0.3.0) for every change. Run `helixio-ai skills install` again after upgrading to update personal skills.

## Install

Use Python 3.12 or later. The package installs Helixio 0.3.0 and Helixio Connect 0.4.0.

```sh
python -m pip install helixio-ai==0.4.0
helixio-ai ask "Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million"
```

To use the MCP server, install the `mcp` extra and add the server to your client.

```sh
python -m pip install "helixio-ai[mcp]==0.4.0"
claude mcp add helixio -- helixio-ai-mcp
```

To add the skills for both assistants, run `helixio-ai skills install`. Claude Code picks them up in the current session, with `/reload-skills` as the fallback. Restart Codex.

## Coverage and limitations

- Browse 61 templates with `helixio-ai products`. These cover all 60 registered product types and the MarketBond helper.
- For native templates, set `HELIXIO_EXAMPLES` to the absolute path of [the Helixio v0.3.0 Python examples](https://github.com/helixio-xyz/helixio/tree/v0.3.0/examples/python).
- Templates expose selected terms. Available risk measures and cash flows vary by product.
- The CLI and MCP tools use synthetic markets. For an internal market data API or Bloomberg Terminal, use Helixio Connect in Python.

Pin the version and verify results independently. APIs may change between releases.
