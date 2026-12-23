# Installation and documentation

Use Python 3.12+ and a dedicated environment. Run `python -m venv .venv`
then activate with `source .venv/bin/activate` on macOS or Linux, or
`.venv\Scripts\Activate.ps1` in Windows PowerShell. Run every command
with the interpreter the user will run the calculation in.

- On Linux x86-64 or arm64, macOS and Windows x86-64, use the pinned PyPI
  install in SKILL.md. Verify OS, architecture and Python version.
- Helixio 0.2.0 ships a Windows x86-64 wheel. On Windows ARM64 with native Python, pip builds from source and needs Rust 1.100+ and MSVC build tools.
- On a platform without a wheel, or to run a revision that is not released,
  use a matching checkout. Install the workspace Rust toolchain (Rust 1.100 or newer) and
  platform build tools first. Verify `rustc --version` and `cargo --version`.
  From the checkout root run `python -m pip install ./crates/helixio`.
  A source build needs build dependencies or a populated offline cache.
- For dataframe conversion use `python -m pip install "./crates/helixio[pandas]"`
  or the `[polars]` extra. Check the corresponding import before conversion.

```python
import sys
import helixio as hlx

print(sys.executable, hlx.__version__, getattr(hlx, "__file__"))
assert callable(hlx.MarketContext)
print(hlx.Book.report.__doc__)
```

If import fails, compare the executable with `python -m pip show helixio`.
Check for a local helixio.py shadowing the extension and reinstall a compatible
build in the same environment. For a missing method check help on the
installed object. Use the repository README for setup and examples/README.md
for the matching checkout. The core synthetic examples need no data source.

Use [the public index](api.md) and [example routes](examples.md) to find a
method, then check its signature with help on the installed object.

## Python formula derivatives

For a custom smooth formula use `hlx.qad`. Check that this module is present
in the installed build. For sensitivities to calibrated market quotes, use
the book risk report. A float-only product call cannot take an active operand.

Example request — Discount USD 100 at a continuous 3% for two years.
Give the gradient in rate and amount order, then check the mixed derivative.

```python
import helixio as hlx

def price(x):
    rate, amount = x
    return amount * hlx.qad.exponential(-2 * rate)

point = [0.03, 100.0]
value, slope = hlx.qad.value_and_gradient(price, point)
h = hlx.qad.hessian(price, point)
assert abs(value - 94.17645336) < 1e-8
assert abs(slope[0] + 188.35290672) < 1e-8
assert abs(slope[1] - 0.94176453) < 1e-8
assert abs(h[0][1] + 1.88352907) < 1e-8
```

Report the rate slope per unit decimal rate. Multiply by 0.0001 to estimate
the USD effect of one basis point. The second entry gives USD per dollar
of cash. Run `python -m workflows.qad_cash_flow` from examples/python to
check both slopes and the unscaled rate curvature. Keep operands within
the callback and use QAD math helpers to preserve derivatives.

## Rust forward derivatives

For a Rust QAD request, first check the user's Helixio checkout for
`crates/helixrs/examples/qad_forward.rs`. Older revisions may lack this
example. Use the checkout's own Rustdoc in that case. These scalar types
are specific to Rust and have no Python constructors.

Example prompt: “Evaluate x²y at x = 3 and y = 4. Show the slope and
curvature in x, then the first derivatives in both inputs.”

Run `cargo run --locked -p helixrs --example qad_forward` in the matching
checkout. Use `FirstOrderForward::with_derivative` for a unit seed in x,
`SecondOrderForward::with_derivatives` for the same direction with zero
initial curvature, and `MultiDirectionForward::with_derivatives` for
independent x and y seeds. Check `first_derivative()` against 24,
`second_derivative()` against 8 and `first_derivatives()` against
`[24.0, 9.0]`. Report the seed order along with the results.
