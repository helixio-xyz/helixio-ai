# Calibration and model checks

Start with the curve role and observable quote units. Retain the input sheet,
helper dates and chosen conventions for review. Inspect fitted values and
residuals before using sensitivities. Report solver failures with the offending
pillar and the input units. Avoid silently dropping instruments.

## Which solve?

- For ordered discount and projection curves, follow `calibration/bootstrapping`.
  Reprice each helper on the finished market. Inspect discount factors and
  forwards across pillar dates before interpreting a smooth fit.
- When one curve depends on another in both directions, use the joint solve
  in `calibration/joint_and_cross_currency`. Give each helper group its
  discount or projection roles. Check the ordered case against independent
  bootstraps, then inspect the coupled basis residuals in quote units.
- For bond fitting inspect `hlx.curves.fit_bond_curve` and confirm settlement,
  clean or dirty quotes and the objective. A fitted curve can have residuals.
- In `calibration/the_jacobian`, compare analytic quote sensitivity with a
  small bump and rebuild. Preserve quote ordering and the bump scale.
- `calibration/credit_and_inflation` distinguishes recovery and survival
  inputs from inflation levels, release lags and known index fixings.
- `calibration/hull_white` distinguishes a pinned parameter from fitted
  mean reversion and volatility. State the exercise grid and calibration
  instruments, report residuals and avoid interpreting unstable parameters.

## Volatility convention

Use `calibration/sabr` for smile fitting. Here a synthetic two-year normal
volatility quote of 92 bp enters as 0.0092. A round trip at the forward
checks the convention. It says nothing about the fit at the wings.

```python
import helixio as hlx

formula, forward, atm, expiry = "HaganNormal", 0.0385, 0.0092, 2.0
beta, rho, nu = 0.5, -0.25, 0.40
alpha = hlx.vols.alpha_from_atm(formula, forward, atm, expiry, beta, rho, nu)
model = hlx.vols.sabr_implied_vol(formula, forward, forward, expiry, alpha, beta, rho, nu)
assert abs(model - atm) < 1e-12
```

For FX, check delta conventions, risk reversals and butterflies in
`fx/fx_vol_surface`. For rates align expiry and underlying tenor. Confirm
the pricing model supports the surface convention and any displacement.
