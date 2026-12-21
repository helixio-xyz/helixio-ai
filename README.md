# Helixio AI

Open source · Apache 2.0

**AI skills for Helixio.** Ask for a curve, a price or a book's risk in plain English. Helixio does the arithmetic. Test offline with synthetic data, or use [Helixio Connect](https://github.com/helixio-xyz/helixio-connect) to access your internal market data API or Bloomberg Terminal.

## Install

Use Python 3.12 or later in a virtual environment. Installing Helixio AI also installs Helixio and Helixio Connect.

```sh
python -m pip install helixio-ai
```

To install from a source checkout, run `python -m pip install .` in the repository root instead.

## Ask

```sh
helixio-ai ask "Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million"
```

The answer is JSON with the engine version, market and trade. On the synthetic close of 2026-09-25 the NPV is USD −134,296.91 and DV01 is −4,557.54 USD per basis point.

The offline CLI needs no model or API key. For portfolio risk, prefix up to 20 swaps, FX forwards or bonds with `Risk:` and separate the positions with semicolons.

## Install assistant skills

Run `helixio-ai skills install` to add all three skills for both clients. To install for one client, append `--target codex` or `--target claude`. Restart the client and choose a skill.

| Task | Codex | Claude Code |
| --- | --- | --- |
| Price instruments in Python | `$helixio` | `/helixio` |
| Work with market data | `$helixio-connect` | `/helixio-connect` |
| Run and replay synthetic valuations | `$helixio-ai` | `/helixio-ai` |

## Run a native template

Use `helixio-ai products` to browse 60 templates covering all 59 Helixio product types and the separate `MarketBond` helper. Running `Example` or `Native:` requires matching example files from the Helixio repository. For Helixio AI 0.2.0, clone the core release once and set the path in the shell that runs the CLI.

```sh
git clone --depth 1 --branch v0.2.0 https://github.com/helixio-xyz/helixio.git helixio-core
export HELIXIO_EXAMPLES="$PWD/helixio-core/examples/python"
helixio-ai products FxOption
helixio-ai ask "Native: FxOption 1 delta=0.30"
helixio-ai ask "Native: FxExotic 1 strike=1.16"
helixio-ai ask "Native: LatticeConvertible 1 credit_spread=0.012"
helixio-ai ask "Native: OvernightIndexedSwap 1 fixed_rate=0.041"
```

In PowerShell, replace the `export` line with `$env:HELIXIO_EXAMPLES = (Resolve-Path .\helixio-core\examples\python).Path`. If you already have the matching checkout, point the variable at its absolute `examples/python` path. Helixio AI checks the files before execution and stops if they differ from the release.

## Links

[helixio.xyz](https://helixio.xyz) · [Docs](https://helixio.xyz/docs/) · [Examples](https://github.com/helixio-xyz/helixio-ai/tree/main/examples) · [Skills](https://github.com/helixio-xyz/helixio-ai/tree/main/skills) · [Contributing](https://github.com/helixio-xyz/helixio-ai/blob/main/CONTRIBUTING.md) · [License](https://github.com/helixio-xyz/helixio-ai/blob/main/LICENSE.md)

The Helixio AI CLI and MCP tools use synthetic market data only. For internal or Bloomberg data, use the Helixio Connect skill with Python. Helixio AI does not route orders.

> [!WARNING]
> **Under active development.** Expect breaking API changes between releases. Verify results independently.
