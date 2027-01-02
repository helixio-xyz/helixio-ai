# Helixio AI

Open source · Apache 2.0

**AI skills and an MCP server for derivatives pricing with Helixio.** Ask for a curve, a price or a book's risk in plain English. Helixio does the arithmetic. Test offline with synthetic data, or use [Helixio Connect](https://github.com/helixio-xyz/helixio-connect) to access your internal market data API or Bloomberg Terminal.

## Install

Use Python 3.12 or later in a virtual environment. Installing Helixio AI also installs Helixio and Helixio Connect.

```sh
python -m pip install helixio-ai
```

Helixio 0.3.0 ships wheels for Linux, macOS and Windows, each for x86-64 and ARM64.

To install from a source checkout, run `python -m pip install .` in the repository root instead.

## Ask

```sh
helixio-ai ask "Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million"
```

The answer is JSON with the engine version, market and trade. On the synthetic close of 2026-09-25 the NPV is USD −134,296.91 and DV01 is −4,557.54 USD per basis point.

The offline CLI needs no model or API key. For portfolio risk, prefix up to 20 swaps, FX forwards or bonds with `Risk:` and separate the positions with semicolons.

## Use the MCP server

Helixio AI includes a local MCP server for derivatives pricing and portfolio risk. Claude Code, Codex and other MCP clients can use it to price swaps, bonds and FX, build a SOFR curve, report book risk and run scenarios. It runs over stdio on your machine, needs no API key and uses synthetic market data only.

Install the `mcp` extra:

```sh
python -m pip install "helixio-ai[mcp]"
```

Then add the server to your client:

```sh
# Claude Code
claude mcp add helixio -- helixio-ai-mcp

# Codex
codex mcp add helixio -- helixio-ai-mcp
```

For a client configured with JSON, add this entry:

```jsonc
{
  "mcpServers": {
    "helixio": { "command": "helixio-ai-mcp" }
  }
}
```

The client starts `helixio-ai-mcp` itself. If it cannot find the command, for example because the package is in a virtual environment, use the full path to `helixio-ai-mcp`. With [uv](https://docs.astral.sh/uv/) you can skip the install and let the client fetch the package:

```sh
claude mcp add helixio -- uvx --from "helixio-ai[mcp]" helixio-ai-mcp
```

Check the connection with `claude mcp list` or `codex mcp list`, then ask:

> Use Helixio to receive fixed 4% on a 5Y USD SOFR swap for USD 10 million. Report the NPV and DV01.

The assistant calls `price_request` and answers from its result, for example:

> The NPV is USD −134,296.91 and the DV01 is USD −4,557.54 per basis point. You receive 4% against a 5Y par rate of 4.3%, so the swap has a negative value to you. It loses more if rates rise.

| Tool | What it does |
| --- | --- |
| `price_request` | Price a complete request in plain English, or a book prefixed with `Portfolio:` or `Risk:` |
| `calibrate_sofr` | Build the synthetic SOFR curve and check its calibration residuals |
| `report_risk` | Report USD risk for a book |
| `explain_portfolio` | Reconcile cash flows to each position's value |
| `scenario` | Reprice a book for a parallel, twist or FX move |
| `market_history` | Get synthetic USD discount factors for past weekdays |
| `search_templates` | Find product templates and their defaults |
| `value_templates` | Value product templates with your overrides |
| `run_example` | Run a bundled example with its original inputs |
| `discover_products` | List the examples and tool schemas |
| `analyze_book` | Validate, price, measure risk and explain a book in one call |
| `diagnose_request` | Check a request for missing terms and unavailable measures |

If a request is incomplete, the server returns `needs_input` instead of guessing the missing terms.

## Check the environment

```sh
helixio-ai doctor --json
```

This runs offline, changes nothing and works even when the pricing engine does not import. It exits with 0 when the base environment is ready and 1 when it is not. To check a specific request instead, use `helixio-ai diagnose`.

```json
{
  "schema_version": 1,
  "ready": true,
  "python": {"version": "3.12.12", "architecture": "arm64"},
  "packages": {
    "helixio": {"version": "0.3.0"},
    "helixio-connect": {"version": "0.4.0"},
    "helixio-ai": {"version": "0.4.0"},
    "pydantic": {"version": "2.12.5"}
  },
  "skills": {
    "bundled": ["helixio", "helixio-ai", "helixio-connect"],
    "targets": {
      "claude": {
        "state": "verified",
        "skills": {"helixio": "verified", "helixio-ai": "verified", "helixio-connect": "verified"}
      },
      "codex": {
        "state": "absent",
        "skills": {"helixio": "absent", "helixio-ai": "absent", "helixio-connect": "absent"}
      }
    }
  },
  "capabilities": {"synthetic": true, "mcp_dependency": false, "bloomberg_dependency": false},
  "findings": []
}
```

- `packages` holds installed versions. A missing package has the version `null`.
- `skills.bundled` lists the intact skills in the package. `skills.targets` compares personal copies for each client and reports `absent`, `verified`, `drifted` or `unreadable`.
- `capabilities.synthetic` means the pricing packages have compatible versions and import.
- `mcp_dependency` and `bloomberg_dependency` only mean that the `mcp` or `xbbg` package is installed. They say nothing about a Terminal connection, permissions or entitlements. Follow the Helixio Connect skill before any live access.

Each problem appears in `findings`. Only a finding with `blocking` set to true makes `ready` false. If the engine does not import:

```json
{
  "code": "import_failed",
  "component": "helixio",
  "blocking": true,
  "hint": "The package is installed but does not import. Reinstall helixio-ai in this Python environment."
}
```

| Code | Blocking | Meaning |
| --- | --- | --- |
| `package_missing`, `version_conflict`, `python_unsupported` | Yes | A required package or version is missing or does not match |
| `import_failed`, `import_crashed`, `import_timeout` | Yes | A required package does not load |
| `skill_resources_invalid` | Yes | Files bundled with the package are missing or damaged |
| `requirement_unchecked` | No | Compare the versions with `python -m pip check` |
| `skills_drifted`, `skills_unreadable` | No | Check personal skills with `helixio-ai skills verify` |

## Install assistant skills

Run `helixio-ai skills install` to add all three skills for both clients. To install for one client, append `--target codex` or `--target claude`. Run `helixio-ai skills verify` with the same options to check installed files and the recorded Python path. Reinstall from the new environment if you move or replace it. In Claude Code the skills are available in the current session. If they do not appear, run `/reload-skills`. Restart Codex before choosing a skill.

| Task | Codex | Claude Code |
| --- | --- | --- |
| Price instruments in Python | `$helixio` | `/helixio` |
| Work with market data | `$helixio-connect` | `/helixio-connect` |
| Run and replay synthetic valuations | `$helixio-ai` | `/helixio-ai` |

### Example: price an asset swap

With the skills installed, ask in Claude Code. In Codex, start with `$helixio` instead.

> /helixio Swap a 4.5% five-year USD bond into SOFR on $10 million face. The bond pays semi-annually on 30/360 and settles on 4 November 2026. Value it on 2 November 2026 with SOFR swap rates of 1Y 3.81%, 2Y 3.75%, 3Y 3.73%, 5Y 3.77%, 7Y 3.84% and 10Y 3.95%. What quarterly spread over SOFR do I get if I buy it at 99, 100 or 101?

The assistant writes the Python and Helixio calculates the spreads:

| Buy at | You receive |
| ---: | ---: |
| 99 | SOFR +91.5bp |
| 100 | SOFR +69.8bp |
| 101 | SOFR +48.1bp |

A cheaper bond leaves more to pay out as spread. The quotes are synthetic, and the wording of the answer will vary.

### Read skills without installing

These commands use the skills bundled with the installed package. They ignore personal copies and write nothing to your home directory.

```sh
helixio-ai skills list --json
helixio-ai skills show helixio
helixio-ai skills export --directory helixio-skills
```

- `list --json` returns `schema_version`, `package_version` and the name and description of each skill.
- `show` prints one `SKILL.md`. Its relative links need an export.
- `export` copies all three skills with their references, compatibility files and notices to a new directory, which you can move. It never replaces an existing path.

Use an export for a temporary workspace or another machine. It records no Python path, so run its commands with an environment that has the matching packages. Use `skills install` for personal skills tied to the current Python environment.

## Run a native template

Use `helixio-ai products` to browse 61 templates covering all 60 Helixio product types and the separate `MarketBond` helper. Both `Example` and `Native:` use bundled synthetic examples offline.

```sh
helixio-ai ask "Example FxOption"
helixio-ai products FxOption
helixio-ai ask "Native: FxOption 1 delta=0.30"
helixio-ai ask "Native: FxExotic 1 strike=1.16"
helixio-ai ask "Native: LatticeConvertible 1 credit_spread=0.012"
helixio-ai ask "Native: OvernightIndexedSwap 1 fixed_rate=0.041"
```

To override the bundled files, set `HELIXIO_EXAMPLES` to the absolute path of
[the pinned examples/python directory](https://github.com/helixio-xyz/helixio/tree/fc6b1d17e323dafdf45a5dabf7412e3a201edc21/examples/python).
Both routes check file digests before execution and stop on a mismatch.

## Links

[helixio.xyz](https://helixio.xyz) · [Docs](https://helixio.xyz/docs/) · [Examples](https://github.com/helixio-xyz/helixio-ai/tree/main/examples) · [Skills](https://github.com/helixio-xyz/helixio-ai/tree/main/skills) · [Contributing](https://github.com/helixio-xyz/helixio-ai/blob/main/CONTRIBUTING.md) · [License](https://github.com/helixio-xyz/helixio-ai/blob/main/LICENSE.md)

The Helixio AI CLI and MCP tools use synthetic market data only. For internal or Bloomberg data, use the Helixio Connect skill with Python. Helixio AI does not route orders.

> [!WARNING]
> **Under active development.** Expect breaking API changes between releases. Verify results independently.
