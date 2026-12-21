# What supplies a market?

Start with the active source's mapping. Compare the requested book's
`demand_for` signature and the market's `demand_of` help with the keys in
the fetch report. The core recipe list describes a bare market. An
answerable mapping recipe describes a route to quotes, not a promise that
observations exist on a given date.

```python
from datetime import date
import helixio as hlx
from helixio_connect import BloombergDummySource

as_of = date(2026, 11, 17)
dummy = BloombergDummySource(seed=42)
active = dummy.mapping
declared = {r.key for r in active.recipes()}
available = {r.key: r for r in active.answerable_recipes()}
print("Trimmed", sorted(declared - available.keys()))
for key, recipe in sorted(available.items()):
    print(key, recipe.discount, recipe.projection, recipe.source)
    for role, template in recipe.discount:
        print(role, [(p.security, p.field) for p in active.pillars(template)][:1])

read_on, members = dummy.benchmark_members("ZAR", as_of)
assert list(members) == ["2Y", "5Y", "10Y"]
print("Synthetic membership only", read_on, members)

base = hlx.MarketContext(as_of).with_data_source(dummy)
answered = base.fetch([("fx", "EUR/USD")])
report = answered.last_fetch() if hasattr(answered, "last_fetch") else answered.fetch_report()
assert set(report["status"]) == {"answered"}
try:
    base.fetch([("fx", "EUR/USD"), ("fx", "ABC/DEF")])
except hlx.SnapshotError as error:
    gaps = error.gaps.to_dict()
    assert gaps["family"] == ["fx"] and gaps["key"] == ["ABC/DEF"]
    print("Unanswered", gaps)
else:
    raise AssertionError("Expected an unmapped pair")
```

If a quote is absent, check the valuation date, fixing calendar, field,
overrides and quote units. For a missing recipe inspect any trimming warning.
A source failure is distinct from an unsupported instrument.

## Check an overlay without a connection

Use a temporary TOML overlay for a dry run. Inspect the resolved row before
using a desk mapping. Never edit the shipped table to change one session.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from helixio_connect import Mapping

with TemporaryDirectory() as folder:
    overlay = Path(folder) / "desk.toml"
    overlay.write_text('[fx]\n"EUR/USD" = "DESK Curncy"\n', encoding="utf-8")
    layered = Mapping.load(overlay)
    assert layered.fx("EUR/USD").security == "DESK Curncy"
    assert layered.fx("USD/JPY") == active.fx("USD/JPY")
```
