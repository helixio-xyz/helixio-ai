# Helixio AI

Open source · Apache 2.0

## Helixio AI 0.2.0

The first release includes three skills for Codex and Claude Code, an offline CLI, a Python SDK and optional MCP and HTTP servers. Helixio performs the calculations. You can run the synthetic examples without a model or an API key.

## Install

Use Python 3.12 or later. The package installs Helixio 0.2.0 and Helixio Connect.

```sh
python -m pip install helixio-ai==0.2.0
helixio-ai ask "Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million"
```

To add the skills for both assistants, run `helixio-ai skills install` and restart your client.

## Coverage and limitations

- Browse 60 templates with `helixio-ai products`. These cover all 59 registered product types and the MarketBond helper.
- For native templates, set `HELIXIO_EXAMPLES` to the absolute path of [the Helixio v0.2.0 Python examples](https://github.com/helixio-xyz/helixio/tree/v0.2.0/examples/python).
- Templates expose selected terms. Available risk measures and cash flows vary by product.
- The CLI and MCP tools use synthetic markets. For an internal market data API or Bloomberg Terminal, use Helixio Connect in Python.

Pin the version and verify results independently. APIs may change between releases.
