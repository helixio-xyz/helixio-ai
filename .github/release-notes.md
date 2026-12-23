# Helixio AI

Open source · Apache 2.0

## Helixio AI 0.3.0

This release lets assistants read the bundled skills without installing them and check a Python environment before pricing.

- `helixio-ai skills list --json` and `helixio-ai skills show NAME` read the three bundled skills without writing any files.
- `helixio-ai skills export --directory DIR` creates a portable copy with references, compatibility files and notices.
- `helixio-ai doctor --json` reports package versions, engine imports, skill status and optional dependencies. It runs offline and works when the engine does not import.
- `skills install` no longer asks Claude Code users to restart.

Helixio and Helixio Connect stay at 0.2.0. Run `helixio-ai skills install` again after upgrading to update personal skills.

## Install

Use Python 3.12 or later. The package installs Helixio 0.2.0 and Helixio Connect.

```sh
python -m pip install helixio-ai==0.3.0
helixio-ai ask "Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million"
```

To add the skills for both assistants, run `helixio-ai skills install`. Claude Code picks them up in the current session, with `/reload-skills` as the fallback. Restart Codex.

## Coverage and limitations

- Browse 60 templates with `helixio-ai products`. These cover all 59 registered product types and the MarketBond helper.
- For native templates, set `HELIXIO_EXAMPLES` to the absolute path of [the Helixio v0.2.0 Python examples](https://github.com/helixio-xyz/helixio/tree/v0.2.0/examples/python).
- Templates expose selected terms. Available risk measures and cash flows vary by product.
- The CLI and MCP tools use synthetic markets. For an internal market data API or Bloomberg Terminal, use Helixio Connect in Python.

Pin the version and verify results independently. APIs may change between releases.
