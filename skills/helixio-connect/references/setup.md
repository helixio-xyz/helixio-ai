# Install and choose data

Use Python 3.12+ and check the active environment with
`python -m pip show helixio helixio-connect`. Helixio AI installs both
dependencies. For Connect alone, run `python -m pip install helixio-connect`.
To reproduce the reviewed setup, use the versions in `compatibility.toml`.
Check the import after switching environments.

```python
import helixio_connect as connect

print(connect.__version__)
assert connect.BloombergDummySource(seed=42).cache.provider == "bloomberg-dummy"
```

| Use case | Selection |
|---|---|
| Default or repeatable synthetic history | BloombergDummySource with the same seed and mapping |
| One fixed synthetic snapshot | synthetic_transport(day) for existing tests |
| Explicit cells or missing fields | FakeTransport in a unit test |
| Historical close | Set the valuation date and use the authorized provider |
| Quotes in a CSV file, pandas or polars | TableSource with `key` and `value` columns and the date. See [the table guide](https://github.com/helixio-xyz/helixio-connect/blob/v0.4.0/docs/table.md) |
| An approved HTTP service | CustomApiSource with the service URL and its own mapping |

Follow [the source and confirmation steps](../SKILL.md) before any Terminal
access, including connection tests. Ask separately before bulk historical
downloads that may consume the user's allowance. Only live Bloomberg
access needs the Bloomberg extra.
On the supported Windows workstation with the Terminal signed in, install
with `python -m pip install "helixio-connect[bloomberg]"`. A failed connection is a source
error. Report it and preserve the requested source.

For a custom API, inspect `help(connect.CustomApiSource)`. Its mapping
stands alone. Use the server's documented identifiers. In a checkout see
docs/customapi.md for the contract and docs/transport.md for synthetic
coverage. A dummy benchmark identifier demonstrates membership only.
