---
name: helixio-connect
description: Install and use helixio-connect for synthetic markets by default with BloombergDummySource, quotes from a CSV file or DataFrame, opt-in Bloomberg Terminal access, or a market data server of your own (`from helixio_connect import BloombergSource, CustomApiSource, TableSource`). Covers choosing and setting a source, reading which Bloomberg ticker answers each helixio key, government benchmarks such as the current 10Y SAGB (`ZAR-GOVT-10Y`), reporting what a source did not serve, and pricing with no Terminal. Use when a request wants prices "off Bloomberg", "live", at a past close, for a benchmark bond, or asks which ticker feeds a curve; load the `helixio` skill for the pricing itself.
---

# helixio-connect

helixio-connect is a set of helixio data sources. helixio works out what a book
needs (curve quotes, fixings, FX spots, vols, bond statics and prices), asks the
source once, and builds the market. The pricing, sizing and carry and roll are
helixio's: see the `helixio` skill. This skill is where the quotes come from.

**Data permissions.** Applicable vendor and third-party agreements govern
retrieval, retention, transfer and redistribution. Fetching a value grants no
permission to copy it to another machine. Keep vendor data in authorized
environments and never include it in public contributions.

Check [compatibility.toml](compatibility.toml) against the active Python
interpreter and package versions before using examples. If versions differ,
inspect installed help and the required symbols. For a missing API, report
the mismatch and use a compatible checkout before running that example.

## Choose the source

Default to `BloombergDummySource(seed=42)` when no provider is specified.
Label results synthetic. These invented values are unsuitable for financial
decisions. When the user has quotes in a CSV file, pandas or polars, use
`TableSource`. Use the user's own server via CustomApiSource when requested.
For mapping questions, read the local files without connecting. For setup
read [installation and sources](references/setup.md).

When choosing between dummy and live Bloomberg, ask “Would you like me to
connect to your live Bloomberg Terminal for this task? Otherwise I'll use
synthetic data.” Skip this question for explicitly offline work. You can
continue a synthetic demo while waiting. For a real quote or close, wait
for an authorized source and use the requested valuation date.
If a real close is unavailable, report the gap. Never substitute a different
date or synthetic observations for requested market data.

### Before using Bloomberg

1. Wait for explicit permission to connect for this task before creating or
   reusing a live source, probing the Terminal or running a live script.
   A logged-in Terminal, a configured global source or a Bloomberg ticker
   alone gives no permission.
2. Check the full request offline using the book's inputs and mapping.
   Treat multiple dates, backfills, fixing series and historical batches
   across securities or fields as bulk history. A single pricing call can
   fetch a whole curve and past fixings. Include cache misses and refreshes.
   If the scope is unclear, treat it as bulk and clarify the bounds first.
3. **Confirm bulk history separately before the first live request.** Give
   the date range, frequency, securities and fields, and estimate the number
   of observations where possible. Explain that this may consume Bloomberg
   download allowance. Wait for an explicit yes covering that scope.
   For example, “Daily closes for the 20 listed securities in June 2026
   (PX_LAST, about 22 trading days) could fetch about 440 observations
   and use your Bloomberg allowance. Proceed with this download?” If declined or unanswered, stay offline.
   Confirm again before expanding the scope or repeating a download.

Bloomberg may impose daily, monthly or other historical download limits.
A single operation can make multiple requests. Check applicable limits with
Bloomberg Support before requesting history. An observation estimate cannot
predict exact usage.

## Set it and price

Run the Python blocks in order. The example uses invented observations.
Bind the source to the market so a shared session cannot silently select
a live provider. The pricing illustration assumes a confirmed receiver
and 10,000 of DV01 per bp.

```python
import datetime as dt
import helixio as hlx
from helixio_connect import BloombergDummySource

day = dt.date(2026, 11, 17)
source = BloombergDummySource(seed=42)

sofr = hlx.templates.get("USD-SOFR-OIS")
probe = sofr.swap(day).with_maturity("5Y5Y").with_fixed_rate(0.04).build()
book = hlx.Book([("probe", probe, 1.0)])
book.attach_market(hlx.MarketContext(day).with_data_source(source))
market = book.market_context()

# "Price 10k usd sofr 5y5y, calculate roll and carry for the next 3mths", using invented data.
fwd = sofr.swap(day).with_maturity("5Y5Y").at_par(market)
desk = hlx.Book(market=market).add("REC-5Y5Y", fwd, dv01=10_000)
carry = desk.carry_roll("3M")  # rebuilds the fetched quotes at the horizon
print(f"5Y5Y mid {fwd.par_rate(market):.4%} on the {day} synthetic example")
print({leg: carry.amount(leg) for leg in ("cash", "carry", "roll", "total")})
```

After each fetch, check what the source left out or answered another way:

```python
fetched = source.last_report
print("complete:", fetched.complete)
for issue in fetched.issues:
    print(issue.kind, issue)  # the key, the security and the reason, never a value
```

Only after the applicable confirmations above, use a fresh market for the
approved date on a supported workstation with the Bloomberg extra installed.

```text
from helixio_connect import BloombergSource
live = BloombergSource()
live_market = hlx.MarketContext(approved_date).with_data_source(live)
live_book = hlx.Book([("probe", probe, 1.0)])
live_book.attach_market(live_market)
```

A market keeps the inputs it already holds. A source separately caches raw
answers and gaps in memory. Reuse the same source across valuation dates.
Setting `cache=False` bypasses the source cache only. A cache miss or a
refresh may contact the provider. If the Helixio build supports it, assign
`updated = market.refresh()` to pick up a correction. For offline work use
the dummy source or a fake transport.
See [setup and source selection](references/setup.md).

## Which ticker answers a key: read the mapping

See [recipes, overlays, benchmarks and missing inputs](references/coverage.md).

The shipped mapping's TOML files state which Bloomberg security answers each
helixio key. Read it, never recall a ticker from memory:

```python
from helixio_connect import Mapping

mapping = Mapping.load()  # the shipped files; pass overlay paths to add your own
row = mapping.pillar("USD-SOFR-OIS", "10Y")
print(row.security, row.field, row.source)  # USOSFR10 Curncy PX_LAST curves/ois.toml
print(mapping.fixing("USD-SOFR").security)  # SOFRRATE Index
for setting in mapping.explain("USD-SOFR-OIS:10Y"):
    print(setting.setting, setting.value, setting.level, setting.source)
zar = mapping.benchmark("ZAR")  # the curve whose members are the SAGB benchmarks
print(zar.curve, zar.generic)  # YCGT0090 Index GTZAR{tenor} Govt
```

[mapping guide](https://github.com/helixio-xyz/helixio-connect/blob/v0.4.0/docs/mapping.md) documents every file, setting and how to correct or extend
one with an overlay, without touching code.

## Government benchmarks: "the 10Y SAGB"

`<ISSUER>-GOVT-<TENOR>` is the bond the issuer's sovereign curve holds at that
tenor on the market's date. `ZAR-GOVT-10Y` was R2035 in May 2025 and is R2037
in November 2026. It is booked under its ISIN like any bond, so the helixio
skill's sizing and carry and roll apply:

```text
market = hlx.MarketContext(day).with_data_source(source)
sagb = market.bond("ZAR-GOVT-10Y")                         # the current 10Y SAGB
book = hlx.Book(market=market).add("SAGB-10Y", sagb.bond.instrument(), dv01=10_000)
day_read, members = source.benchmark_members("ZAR", day)   # {"1Y": ..., "5Y": ..., "10Y": ...}
```

The tenors offered are the curve's tenors on that day, not a fixed list. On
2026-11-20 ZAR had no 2Y or 3Y. A tenor with no member is refused with a
warning listing the tenors held, never answered with the nearest. When that
happens, call `benchmark_members`, offer the tenors with their bonds (the 1Y is
a bill), and wait for the user's choice. A weekend reads the Friday's members.

## Single-name CDS: "5Y Brazil CDS"

Some 470 single names are mapped on the standard tenors, 6M to 10Y:
emerging-market sovereigns, and the constituents of CDX North America
Investment Grade and High Yield, iTraxx Europe and iTraxx Crossover. A curve
is keyed by its full identity, `ENTITY/SENIORITY/CLAUSE/CCY`, where the entity
is Bloomberg's bond ticker: `BRAZIL/SeniorUnSec/CR14/USD`,
`IBM/SeniorUnSec/XR14/USD`, `VW/SeniorUnSec/MM14/EUR`. Find the key before
booking, and do not guess one:

```python
names = [e.key for e in mapping.credit_entries() if e.kind == "credit"]
print([key for key in names if key.startswith(("BRAZIL/", "REPSOU/"))])  # REPSOU is South Africa
```

A name whose ticker is not obvious is found by its full name, which is the
comment above its entry in `credit/sovereigns.toml`, `credit/investment_grade.toml`
or `credit/high_yield.toml` beside the mapping (`entry.source` names the file).
Book the swap on the reference, the key without its currency, with the helixio
skill: `hlx.products.credit_default_swap(day, "BRAZIL/SeniorUnSec/CR14", "USD", 5, ...)`.
A name that is not mapped is a gap: say so, and offer
the [release script](https://github.com/helixio-xyz/helixio-connect/blob/v0.4.0/scripts/find_cds.py) from the matching checkout with `python scripts/find_cds.py --ticker "<its 5Y security>"`, which prints the
entry for an overlay. This script checks recent price history on the live
Terminal. Apply both confirmations before running it.
A distressed name may raise `hlx.CalibrationError`;
report it, do not drop tenors to force a curve.

## When a source does not answer

- `hlx.SourceError` caused by `helixio_connect.IncompleteMarketData`: a curve,
  credit curve or vol surface has some quotes missing, so the source refused it.
  `error.__cause__.report.omitted` lists each one. Report them all and give no
  price. A price from an incomplete curve can be materially wrong. Create the
  source with `incomplete="warn"` only if the user accepts the listed
  omissions, and repeat them beside the result.
- `source.last_report.substituted`: quotes answered another way, such as an
  earlier deposit print or a modelled convexity adjustment. These do not stop
  the price. Report them with it.
- `source.last_report.old`: quotes for today last updated more than five business
  days ago. They are still used, so report each one with its date. Create the
  source with `old_quotes="raise"` to refuse them, or set `max_quote_age`.
- Any other `hlx.SourceError`: the provider, connection or request failed.
  Report the cause.
- `hlx.SnapshotError`: the source did not supply everything. `.gaps` names
  each missing input as `family` and `key`. Report every gap by name and ask
  for the data; do not fill one.
- A key the mapping does not serve (for example `NZD-NZIONA`, which has no
  Bloomberg series) is not asked: it shows up as a gap.
- A curve recipe the mapping trims is warned by name, with its file
  ([mapping guide](https://github.com/helixio-xyz/helixio-connect/blob/v0.4.0/docs/mapping.md), "Recipes are trimmed"). Repeat the warning.
- A JIBAR swap (`ZAR-JIBAR-3M-IRS`) values on the mapping's ZAR recipe, which
  projects 3M JIBAR off the SASW swaps over the ZARONIA discount. With no
  source set, helixio's own ZAR recipe builds ZARONIA alone, and the recipe
  is stated in code as in the helixio skill's SAGB example.

## What to tell the user

- Identify the source, valuation date and seed for synthetic runs.
- The close the market is on, and every gap, substitution or warning the source
  reported.
- For a benchmark name, the bond it resolved to and the day the curve was read.
