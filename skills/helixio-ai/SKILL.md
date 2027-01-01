---
name: helixio-ai
description: Run and verify synthetic HelixIO valuations, native product templates, financing examples and portfolio risk reports. Use for language extraction, tool schema checks and replay.
---

Check [compatibility.toml](compatibility.toml) against the installed packages. Report a version mismatch before replaying records. Use the `helixio` skill for direct library work and `helixio-connect` for data sources.

Run `helixio-ai tools` in the configured environment to inspect the current schemas. Use only synthetic examples. Keep credentials and private trade data out of prompts.

1. Ask for missing terms. For a swap, check fixed side, percentage, tenor and USD amount. For a forward, check EUR side and amount, USD per EUR rate and ISO value date. For a USD fixed bond, check coupon percentage, issue, maturity and face. Confirm semiannual ACT/ACT.ICMA terms. Never invent inputs.
2. Pass the original text unchanged as a single argument to `helixio-ai ask` using an argument array. Avoid shell interpolation. Use the offline default unless the user explicitly requests a provider. With MCP, pass the original text verbatim to `price_request`.
3. Stop on errors or `needs_input`. On `needs_confirmation`, present the proposal for review and wait. Only use `helixio-ai price -` with explicitly approved JSON via stdin.
4. On `priced`, compare normalized terms with the original request. Report the synthetic close, dates, engine version, USD NPV and returned metric with units. Preserve the sign. Never supply a model-generated price.

5. On `built`, report node dates and verify the residual for each calibration swap. The curve uses the fixed synthetic SOFR sheet.
6. For `Portfolio:` and `Risk:`, preserve the semicolon-separated position order. Check each position against its input and reconcile totals. Use SOFR for all USD positions in the book. The standalone forward uses flat USD discounting. Distinguish zero-rate DV01 from par DV01. Sum the SOFR buckets against par DV01 and keep USD per basis point units.

See the release examples for [portfolio.py](https://github.com/helixio-xyz/helixio-ai/blob/v0.4.0/examples/portfolio.py), [offline.py](https://github.com/helixio-xyz/helixio-ai/blob/v0.4.0/examples/offline.py), [tool_call.py](https://github.com/helixio-xyz/helixio-ai/blob/v0.4.0/examples/tool_call.py).

## Choosing analytics

A price or portfolio NPV can stand alone. Accept it without sensitivities or
a bond price breakdown. For a calculation requiring an omitted bond clean
quote, use the core skill with **100.0 per 100 face** and disclose assumed
par. Preserve explicit inputs, computed prices and requests for market data.

When asked for risk, infer measures by instrument unless the user names them.
For bonds and interest rate swaps, report DV01 and bucketed risk. The
synthetic `Risk:` route returns SOFR par buckets and their par DV01 total.
Use the core skill for zero-rate buckets (`DV01_BUCKETED`), CDS or CDS index
risk (`CS01`), and other unsupported requests. Preserve the original market
and terms. Keep credit and rates measures separate in mixed portfolios.

## Extended workflows

- Discover products with `helixio-ai products`. For `Example PRODUCT` use the bundled example and report that the terms are fixed. Keep its close separate from the SOFR book.
- Use `USD history 3 days ending 2026-09-25` for seeded Connect observations. Report gaps. Read a stored pillar with `follow FILE "node AS_OF PILLAR"`. Keep history offline. AI replay verifies the saved JSON result. Connect no longer reads recording files.
- Use local `import FILE` for synthetic CSV, Excel, JSON or FpML. Never give a model a local path or send it file contents. For FpML verify party, currency and data needs before using `--value`.
- Use `follow FILE explain` to check cash-flow residuals. For scenario follow-ups confirm units. Parallel and twist shifts use basis points, FX spot uses relative percent and the separate call example uses volatility percentage points. Include both base and shocked values.
- Reproduce signed amounts and units with `replay FILE`. For FpML add `--fpml SOURCE`. Stop if the record differs. Keep the original record unchanged.
- Use `evaluate` offline by default. Distinguish parser checks from provider measurements. Only send the synthetic evaluation cases to a provider on explicit request. Report unknown token costs as unavailable.

## Native templates and workflows

Run `helixio-ai products QUERY` or MCP `search_templates` first. Read the currency, unit, factory and defaults. Use `Native: FxOption 1 delta=0.30` for a signed position in the example on its pinned market. Use decimal rate overrides. Ask for clarification if the request changes a date or term outside the template. Preserve the product name, size and all explicit overrides.

The 61 templates cover 60 registered products and the `MarketBond` helper. They use Helixio `fc6b1d17e323dafdf45a5dabf7412e3a201edc21`. Use the bundled files offline. Only set `HELIXIO_EXAMPLES` to override them with that revision’s `examples/python` directory. Stop on a digest mismatch. Check the recorded revision and terms before replay. Never substitute a vanilla payoff for an exotic one.

- `Native: FxExotic 1 strike=1.16` uses the EUR/USD digital call. The fixed example also shows geometric Asian and quanto options. Use the core skill for those payoffs.
- `Native: LatticeConvertible 1 credit_spread=0.012` uses the callable and puttable note with early conversion and a flat credit spread. Keep it separate from `ConvertibleBond`, which converts at maturity.
- `Native: BasketOption 1 strike=195` uses the two-asset basket call. Its market is dated 2026-01-01 and the others 2026-11-02, so price it on its own.
- `Native: OvernightIndexedSwap 1 fixed_rate=0.041` receives fixed on a fresh 10Y USD SOFR swap. The example also shows a seasoned payer. Do not use this template for forward starts or seasoned trades.

For financing, distinguish the fixed demonstration from the editable terms.

- Inspect `helixio-ai products Repo` and match the exact product. `Native: Repo 1 rate=0.035` sets a 3.5% term repo rate. The other editable fields are `price` and `nominal`. A negative multiplier reverses the position sign. It does not change the contract terms.
- Use `Example BondTotalReturnSwap` to compare coupon reinvestment horizons and the fixed funding calculation after a reset. The restated swap starts at the last reset with its agreed clean price. The native template exposes only `initial_price` and `notional`. Never infer a reset price or map a funding margin to a price override.

Use `workflow` or MCP `analyze_book` to validate and inspect each stage. Report a missing measure as unavailable. Separate currency totals and explain when templates use different markets. Use `diagnose` for validation or market failures. Compare the input and output hashes on replay. Use the local SDK or loopback API for structured workflows. Run `compare` with remote providers only on explicit request.
