# Desk terminology

Use the tables to translate a desk request into Helixio calls. Confirm any
ambiguous terms that affect the trade before booking it.

## Size and direction

| Says | Means | helixio |
|---|---|---|
| `10k`, `25k` on a rate trade | confirm DV01 per bp or notional first | `book.add(id, instrument, dv01=10_000)` |
| `10k` on a bond outright ("10k of SAGBs") | confirm face amount or DV01 | as above; ask when unsure |
| `mm`, `m`, `50mm` | millions of notional | `.with_notional(50e6)` |
| `yard`, `yds`, `2 yards` | billions of notional (one yard = 1bn) | `.with_notional(2e9)` |
| `pay`, `payer`, `pay fixed` | pay the fixed rate; positive DV01 | `.with_side("payer")` |
| `rec`, `receive`, `receiver` | receive fixed; negative DV01 | `.with_side("receiver")`, the default |
| no direction | confirm the side before a signed valuation | — |
| `long` / `short` a bond | hold / sell it; short is a negative DV01 target or quantity | `dv01=-10_000` |

## Tenors and structures

| Says | Means | helixio |
|---|---|---|
| `5y`, `10y` | a spot-start swap of that tenor | `.with_maturity("5Y")` |
| `5y5y`, `1y1y`, `2y2y` | a swap of the second tenor starting the first tenor forward | `.with_maturity("5Y5Y")` |
| `5y vs 10y`, `5s10s`, `2s10s` | a curve spread: long tenor's par less short tenor's, in bp | two `par_rate` reads, differenced × 1e4 |
| steepener | receive the short tenor, pay the long; gains if the curve steepens | two legs, each `dv01=` |
| flattener | pay the short tenor, receive the long | two legs, each `dv01=` |
| `2s5s10s` fly | 2 × belly less the wings, in bp | three `par_rate` reads |
| IMM, IMM dates | the third Wednesday of Mar/Jun/Sep/Dec | `hlx.dates.next_imm_date(...)`, `hlx.dates.imm_code_to_dates(...)` |
| `H7`, `M7`, `U7`, `Z7` | a futures contract month and year (Mar/Jun/Sep/Dec 2027) | `"MAR27"` as a sheet locator |
| ZARONIA, SOFR, ESTR, SONIA | the overnight index; picks the OIS template | `hlx.templates.get("ZAR-ZARONIA-OIS")` |
| JIBAR, EURIBOR, BBSW | the term index; picks the IRS template | `hlx.templates.get("ZAR-JIBAR-3M-IRS")` |

## Prices and quotes

| Says | Means | helixio |
|---|---|---|
| price, mid, "where is" | the par rate at mid on the market | `instrument.par_rate(market)` |
| bp, beeps | 0.0001 in a rate; 1/100 of a percent | rates in helixio are decimals |
| swap spread, "vs SAGB", "vs UST" | **swap rate less government yield** at the tenor, not a curve spread | the bond's `yield_` and the swap's `par_rate` |
| ASW, asset swap spread | the floating spread that swaps a bond to par | `hlx.products.asset_swap` |
| Z-spread, Z | the spread over the discount curve that reprices the bond | `hlx.bonds.z_spread(...)` |
| SAGB 10Y, the 10Y, benchmark, on-the-run | the issuer's current benchmark at that tenor | `market.bond("ZAR-GOVT-10Y")` with a configured benchmark source |
| clean / dirty | price without / with accrued | `"clean"` / `"dirty"` arguments |

## Carry and roll

| Says | Means | helixio |
|---|---|---|
| carry | the P&L of time passing; for a swap with forwards realised, for a bond at constant yield, net of repo | `book.carry_roll("3M")`: the `carry` leg |
| roll, roll-down | the P&L of rolling down an unchanged curve | the `roll` leg |
| carry and roll, C+R | both, with the cash paid in between | the `total` leg |
| `3mths`, `3m`, `next quarter` | the horizon | `"3M"`; a date also works |
| repo, GC, specials | the rate a bond is financed at | `market.with_repo_curve(...)`; else discount + `repo_spread` |

## Common analytics

| Task | Helixio |
|---|---|
| Price a swap and report risk, carry and roll | Build a template swap and use `par_rate`, `book.report` and `book.carry_roll` |
| Read a forward rate | `market.curve("discount(USD)").forward_rate(start, end)` |
| Inspect curve inputs | Check the quote sheet, `market.contents()` and the configured source’s key mapping |
| Calculate bond yield and spread | `bond.yield_`, `hlx.bonds.z_spread`, `market.bond(id)` |
| Look up security details | `market.security(id)` |

## Worked example

```python
import datetime as dt
import helixio as hlx

today = dt.date(2026, 11, 20)
# Illustrative quotes, made up: not market data.
m = hlx.MarketContext(today).with_recipe_quotes(
    "USD", {"USD-SOFR-OIS": {"1Y": 0.0372, "2Y": 0.0362, "5Y": 0.0368, "10Y": 0.0389, "30Y": 0.0405}})
sofr = hlx.templates.get("USD-SOFR-OIS")
rec_5y = sofr.swap(today).with_maturity("5Y").with_side(hlx.products.Side.Receiver).at_par(m)
pay_10y = sofr.swap(today).with_maturity("10Y").with_side(hlx.products.Side.Payer).at_par(m)
steepener = hlx.Book(market=m).add("REC-5Y", rec_5y, dv01=10_000).add("PAY-10Y", pay_10y, dv01=10_000)
spread_bp = (pay_10y.par_rate(m) - rec_5y.par_rate(m)) * 1e4
fwd = m.curve("discount(USD)").forward_rate(dt.date(2027, 11, 22), dt.date(2028, 11, 22))
next_imm = hlx.dates.next_imm_date(today)
print(f"5s10s {spread_bp:+.1f}bp; steepener carry/roll:", steepener.carry_roll("3M").records().to_map("leg", "value"))
```
