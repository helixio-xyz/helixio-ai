# Worked examples for Helixio 0.3.0

Use a matching checkout of https://github.com/helixio-xyz/helixio at
v0.3.0 when available. Each entry is relative to examples/python
without the .py extension. Run from that directory with the shared synthetic
market package present. For example, run `python -m rates.interest_rate_swap`.
The Rust companion lives in examples/rust/examples under the same group.
Without a checkout use the installed skill's worked examples and help.

```python
import helixio as hlx

print(hlx.__version__)
```


## bonds

- `bonds/amortising_bond` A sinking-fund bond beside its bullet twin at the 2 November 2026 close, in six steps.
- `bonds/asset_swap` An asset swap at the 2 November 2026 close: a fixed bond quoted as a floating spread.
- `bonds/bond_future` A Treasury note future at the 2 November 2026 close: factors, basket, CTD.
- `bonds/bond_future_option` An option on the 10-year note future at the 2 November 2026 close.
- `bonds/bond_handle` A bond by identifier: the market fetches what it lacks and reads the bond.
- `bonds/bond_option` A European option on a Treasury-style note at the 2 November 2026 close.
- `bonds/bond_quote` A bond's closing quote held on the market: the price is the input, the spread is derived.
- `bonds/callable_bond` A callable corporate bond at the 2 November 2026 close: the issuer's option.
- `bonds/catastrophe_bond` A catastrophe bond at the 2 November 2026 close: coupons and principal at risk to one event.
- `bonds/convertible_bond` A convertible bond at the 2 November 2026 close: a bond and a call on the share.
- `bonds/fixed_rate_bond` A ten-year US Treasury-style note at the 2 November 2026 close, in nine steps.
- `bonds/floating_rate_note` A EURIBOR floating-rate note at the 2 November 2026 close, in four steps.
- `bonds/inflation_linked_bond` A CPI-linked bond at the 2 November 2026 close, on the published US CPI-U.
- `bonds/linker_street_conventions` Street quoting conventions for inflation-linked bonds, UK, Australia and Brazil, in 5 steps.
- `bonds/mortgage_pool` How faster prepayment changes the life of a seasoned mortgage pool.
- `bonds/pik_bond` A payment-in-kind bond at the 2 November 2026 close: coupons paid in more bond.
- `bonds/repack_note` A single-asset repack note at the 2 November 2026 close: an SPV, a bond, a swap, and the gap.
- `bonds/spread_measures` A corporate bond quote at the 2 November 2026 close, read as cash, yield and spreads.
- `bonds/structured_note` A bank's EURIBOR-linked note at the 2 November 2026 close: coupons, face, issuer.
- `bonds/zero_coupon_bond` A zero-coupon bill at the 2 November 2026 close: one payment, several yields.

## calibration

- `calibration/bootstrapping` Bootstrapping curves from par quotes and custom calibration instruments.
- `calibration/credit_and_inflation` A credit curve from par spreads, and an inflation curve from breakevens.
- `calibration/hull_white` Hull-White calibrated to the swaptions a callable bond implies, and pinned.
- `calibration/hull_white_joint` Hull-White's mean reversion and volatility fitted together, in six steps.
- `calibration/joint_and_cross_currency` Curves solved together, and a currency's curve under another's collateral.
- `calibration/sabr` SABR: a smile from four parameters, and the parameters from a smile.
- `calibration/the_jacobian` The Jacobian of a calibration: how each pillar moves with each quote.

## cashflows

- `cashflows/cashflow_records_and_pricing_seam` Cashflow records and the pricing seam: the rows behind a value, and the prints behind the rows.
- `cashflows/cms_coupons` CMS coupons: a coupon that pays a swap rate.
- `cashflows/coupon_options` Caps, floors, collars and digitals on a leg's EURIBOR coupons.
- `cashflows/inflation_coupons` Inflation coupons: year-on-year, CPI-indexed, and an indexed redemption.
- `cashflows/legs_and_coupons` From a schedule to two legs, with every fixed coupon checked by hand.
- `cashflows/multi_reset_coupons` A multi-reset coupon: several EURIBOR fixings, one payment.

## collateral

- `collateral/basket_stress` Measure how a haircut shock and a fall in bond prices change CVA.
- `collateral/counterparty_csa` A counterparty's CSA decides which curve discounts a trade, in four steps.
- `collateral/cross_currency_csa` A cross-currency swap under a USD and a EUR CSA, in four steps.
- `collateral/csa_discounting` A CSA named by the currency it posts, and what it does to a USD swap, in four steps.
- `collateral/swap_credit_adjustments` CVA and DVA of one uncollateralised SOFR swap, in five steps.

## credit

- `credit/base_correlation` Base correlation from tranche quotes, and the index skew, in six steps.
- `credit/cdo_tranche` A synthetic CDO tranche on a credit index, in eight steps.
- `credit/cds` A single-name credit default swap, marked from par spreads, in eight steps.
- `credit/cds_option` An option on a credit default swap, payer and receiver, in seven steps.
- `credit/credit_linked_note` A credit-linked note: a bond that carries a name's default risk, in seven steps.
- `credit/credit_linked_swap` A credit-linked swap: legs whose cash depends on a name surviving, in eight steps.
- `credit/index_cds` An index credit default swap: protection on a whole basket of names, in seven steps.
- `credit/nth_to_default` An nth-to-default basket: protection on the first, second... default, in eight steps.

## curves

- `curves/curve_helpers` Curve helpers at the 2 November 2026 close: three sets of calibration instruments a rates desk builds by hand.
- `curves/curve_pin` Pin a curve node past the last quote, where no swap reaches, in six steps.
- `curves/discount_curves` A discount curve at the 2 November 2026 close: what it answers, what it is
- `curves/fx_and_basis_recipes` A market built from recipes: discount curves, an FX spot, FX swaps and the cross-currency basis, in five steps.
- `curves/inflation_curves` An inflation curve: a price index's level by date, anchored on the last
- `curves/parametric_and_step_curves` Two curves that are not interpolated through quotes: a parametric curve
- `curves/recipe_helpers` Every curve helper a recipe builds from, one recipe role at a time, in seven steps.
- `curves/spread_and_repo_curves` Spread curves: what an issuer's discounting adds over its currency's curve,
- `curves/survival_curves` A survival curve: the probability an issuer has not defaulted by a date,

## equity

- `equity/basket_option` European options on two synthetic USD prices, one Act/365F year.
- `equity/equity_option` Single-stock options on a fictional share, at the 2 November 2026 close.
- `equity/equity_total_return_swap` Equity total return swaps, on one name and on a basket, at the 2 November 2026 close.

## financing

- `financing/bond_basket_trs` A total return swap on a basket of bonds: three bonds, one funding leg, in seven steps.
- `financing/bond_forward` A bond forward: a bond bought today for delivery later, financed by repo, in seven steps.
- `financing/bond_trs` A bond total return swap: a bond's return for a funding leg, in seven steps.
- `financing/fee` A standalone fee: one known amount on one date, in six steps.
- `financing/loan` A term loan, fixed and floating, amortising, credit-risky and callable, in eight steps.
- `financing/repo` A repo: cash borrowed against a bond, its haircut, term and open, in eight steps.
- `financing/securities_loan` A securities loan: a bond lent for a fee, against securities or cash, in seven steps.
- `financing/tri_party_repo` A tri-party repo: cash against a basket an agent allocates, in seven steps.

## foundations

- `foundations/calendars` Business-day calendars around the 2 November 2026 close, in eight steps.
- `foundations/dates_and_periods` Tenors, month arithmetic, and the dates a market names rather than counts.
- `foundations/day_counts` Day counts: one coupon period under twelve conventions, rebuilt by hand, in eight steps.
- `foundations/errors_and_vocabularies` Closed vocabularies, refused inputs, and the error each layer raises.
- `foundations/indices_and_fixings` Indices and fixings: what a floating rate is, and what a market must hold of it.
- `foundations/schedules` Schedules: the accrual grid every coupon sits on, in ten steps.
- `foundations/templates_and_builders` Templates and builders: from a registry code to a booked trade, in seven steps.
- `foundations/the_dated_market` The dated market: quote sheets, recipes, dates, a data source, a book, in six steps.

## fx

- `fx/fx_barrier_option` EUR/USD barrier options, a recorded exercise and a vanna-volga price in 7 steps.
- `fx/fx_forward` An outright EUR/USD forward at the 2 November 2026 close, in seven steps.
- `fx/fx_option` A EUR/USD option quoted by its delta, at the 2 November 2026 close.
- `fx/fx_swap` A spot-against-one-year EUR/USD FX swap at the 2 November 2026 close.
- `fx/fx_vol_surface` The EUR/USD vol surface at the 2 November 2026 close: smiles, deltas, strikes.
- `fx/ndf` A USD/INR non-deliverable forward at the 2 November 2026 close.
- `fx/ndo` A USD/INR non-deliverable option at the 2 November 2026 close.
- `fx/straddle_and_strangle` An ATM straddle and a 25-delta strangle on EUR/USD, at the 2 November 2026 close.

## inflation

- `inflation/inflation_caps_and_floors` US CPI inflation caps and floors, zero-coupon and year-on-year.
- `inflation/yoy_inflation_swap` A US CPI year-on-year inflation swap.
- `inflation/zero_coupon_inflation_swap` A US CPI zero-coupon inflation swap, priced from breakeven quotes.

## rates

- `rates/bermudan_swaption` A SOFR Bermudan swaption on the Hull-White lattice, in six steps.
- `rates/callable_swap` A cancellable SOFR swap on the Hull-White lattice, in six steps.
- `rates/cap_floor` Caps and floors on SOFR and EURIBOR at the 2 November 2026 close, in six steps.
- `rates/cms_spread` CMS spread coupons, a bet on the slope of the swap curve, in 6 steps.
- `rates/cms_swap` A EUR CMS swap at the 2 November 2026 close, in six steps.
- `rates/conventions` USD, EUR and GBP rates conventions side by side, in six steps.
- `rates/cross_currency_swap` A EUR/USD cross-currency basis swap at the 2 November 2026 close, in six steps.
- `rates/european_swaption` A 1Y5Y SOFR European swaption at the 2 November 2026 close, in six steps.
- `rates/float_float_swaption` A swaption on a EURIBOR 6M against 3M basis swap at the 2 November 2026 close, in six steps.
- `rates/forward_starting_swap` A USD SOFR 2Y2Y forward-starting swap on the 2 November 2026 close, in six steps.
- `rates/fra` A EURIBOR 3M forward rate agreement at the 2 November 2026 close, in six steps.
- `rates/interest_rate_swap` A EURIBOR 3M interest rate swap at the 2 November 2026 close, in six steps.
- `rates/money_market_deposit` A USD money-market deposit at the 2 November 2026 close, in five steps.
- `rates/non_deliverable_swaps` Non-deliverable swaps in won and rupees at the 2 November 2026 close, in six steps.
- `rates/overnight_indexed_swap` A USD SOFR overnight indexed swap at the 2 November 2026 close, in six steps.
- `rates/overnight_settlement` How a SOFR swap's floating coupon settles at the 2 November 2026 close: margin and rounding.
- `rates/range_accrual` A range accrual on EURIBOR 3M, coupon and leg, in 6 steps.
- `rates/rate_futures` Three-month SOFR futures at the 2 November 2026 close, in seven steps.
- `rates/rate_vol_surface` Loading a rates vol grid at the 2 November 2026 close, in seven steps.
- `rates/scheduled_products` Eight contracts on one explicit EUR payment schedule at the 2 November 2026 close, in seven steps.
- `rates/swap_carry_roll` A 10k DV01 USD SOFR 5Y5Y receiver, and its carry and roll for the next
- `rates/tenor_basis_swap` An €STR against EURIBOR 3M tenor basis swap at the 2 November 2026 close.
- `rates/zero_coupon_swap` A EURIBOR zero-coupon swap at the 2 November 2026 close, in six steps.

## workflows

- `workflows/accrue_perpetual_funding` Working out the funding of a perpetual future, in five steps.
- `workflows/book_crypto_option` Booking a European crypto option in three steps.
- `workflows/book_trades_from_fpml` Book trades from FpML confirmations, and value what was booked.
- `workflows/book_with_a_csa_counterparty` Book a USD swap facing a counterparty whose CSA posts EUR collateral.
- `workflows/explain_account_margin` Margin a hedged and an unhedged account under the manager in force, and explain the difference.
- `workflows/explain_intraday_option_pnl` Explaining the P&L of an option through its last day, in three steps.
- `workflows/explain_intraday_perpetual_pnl` Explaining the P&L of perpetual futures between two UTC times, in four steps.
- `workflows/explain_intraday_spot_pnl` Explaining the P&L of a spot holding that moves between accounts, in three steps.
- `workflows/fit_listed_vols` Fitting a volatility surface to a crypto option chain, in five steps.
- `workflows/hedge_option_package` Hedging an option package with a perpetual through expiry, in four steps.
- `workflows/map_liquidation_and_close_part` How far an account is from liquidation, and what closing part of it does, in four steps.
- `workflows/margin_an_account_with_open_orders` Standard margin of an account with mixed collateral and open orders, in four steps.
- `workflows/mark_a_daily_close` Mark a daily close: value a book, keep what failed, roll to the next day.
- `workflows/predict_and_reconcile_pnl` Predicting a book's P&L from its risk and reconciling it to the explain, in eight steps.
- `workflows/price_settlement_window` Price and settle an ETH option during a spot averaging window.
- `workflows/qad_cash_flow` Differentiate a discounted cash flow with respect to its rate and amount.
- `workflows/reconcile_perpetual_subaccount` Perpetual trades from booking to close and a venue's statement, in five steps.
- `workflows/reconstruct_perpetual_marks` Impact prices from an order book, and a perpetual's mark rebuilt from its
- `workflows/refresh_a_moved_market` Refresh a moved market: ask the source again for what was fetched, in seven steps.
- `workflows/replay_intraday_fixings` Replay a synthetic BTC-USD index across midnight UTC.
- `workflows/replay_perpetual_ledger` Replaying a perpetual position's events into its cash, in three steps.
- `workflows/report_a_books_risk` Report a book's risk: value, DV01, par DV01 and the par ladder in one call.
- `workflows/settle_perpetuals_in_other_assets` Perpetuals that pay in the coin or in a third asset, in three steps.
- `workflows/slice_a_portfolio_by_desk` Slice a portfolio by desk: books with metadata, risk and P&L by group.
- `workflows/sofr_desk_day` A USD SOFR desk's day at the 2 November 2026 close, in seven steps.
- `workflows/stress_portfolio_margin` Margining options, a perpetual and collateral together, in four steps.
