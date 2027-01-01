# Public Python API

Use these headings to locate an owner, then ask for help on that object
or a member. Prefix each heading with the package alias and a dot. For the
package row itself use the alias alone. The installed signature and its
defaults take precedence when versions differ.

```python
import helixio as hlx

print(hlx.MarketContext.recipes.__doc__)
```

## Package

`Book`, `BookCache`, `Calendar`, `CalibrationError`, `CollateralAsset`, `CollateralBasket`, `CollateralPath`, `ColumnKind`, `ConvergenceError`, `Counterparty`, `CurveError`, `Demand`, `ExposureProfile`, `FinancingLifecycle`, `HelixError`, `Index`, `IndexKind`, `Instrument`, `IntradayFixing`, `IntradayFixings`, `Leg`, `Lens`, `MarginAgreement`, `MarketContext`, `MarketData`, `MarketDataError`, `MarketKind`, `MissingFixingError`, `MissingFxRateError`, `MissingMarketInputError`, `NoLadderError`, `Portfolio`, `PricingError`, `RecipeAsk`, `Records`, `RiskError`, `RiskFrame`, `RiskPool`, `Scenario`, `SecurityAnswer`, `SecurityAsk`, `Selector`, `SnapshotError`, `SolveError`, `SourceError`, `Template`, `Trade`, `TradeLifecycle`, `WrongWayRisk`, `__version__`, `bonds`, `calibration`, `credit`, `curves`, `data_source`, `dates`, `fpml`, `fx`, `legs`, `linker`, `models`, `products`, `qad`, `rates`, `risk`, `set_data_source`, `templates`, `vols`

### Book

`add`, `attach_market`, `available_measures`, `carry_roll`, `carry_roll_by_trade`, `credit_bumps`, `explain_pnl`, `extend`, `fetch_market_data`, `financing_lifecycle`, `financing_pnl`, `financing_report`, `financing_risk`, `from_fpml`, `implied_vol`, `install_market_data`, `label`, `labelled`, `last_fetch`, `market_context`, `market_data_demand`, `market_vega`, `npv`, `npv_by_trade`, `predicted_pnl`, `recipe_ask`, `refresh_market_data`, `report`, `report_by_trade`, `reporting_in`, `reset_pnl`, `risk`, `scaled`, `through`, `trades`, `under`

### BookCache

`npv_on`, `prices`, `risk_on`

### Calendar

`add_business_days`, `adjust`, `advance`, `amended`, `business_days`, `business_days_between`, `expression`, `from_holidays`, `holidays`, `is_business_day`, `is_end_of_month`, `is_holiday`, `is_month_end_anchor`, `is_weekend`, `join`, `last_business_day_of_month`, `name`, `next_business_day`, `previous_business_day`, `settle`

### ColumnKind

`Date`, `Number`, `Text`, `code`, `members`, `parse`

### Counterparty

`acronym`, `collateral_currency`, `collateral_for`, `csa`

### Demand

`as_of`, `asks`, `bond_quotes`, `credit`, `equity_spots`, `fixings`, `future_prices`, `fx`, `fx_vols`, `keys`, `out_of_scope`, `recipe_ask`, `reporting`, `strips`, `unresolved`

### ExposureProfile

`adjustments`, `records`, `wrong_way_adjustments`

### FinancingLifecycle

`book_at`, `events`, `unwind`

### Index

`business_day_convention`, `code`, `codes`, `currency`, `day_count`, `end_of_month`, `fixing_calendar`, `fixing_date`, `fixing_lag_days`, `forecast`, `fx`, `ibor`, `inflation`, `interpolation`, `kind`, `maturity_date`, `name`, `observation_lag_months`, `overnight`, `pair`, `publication_frequency`, `reference_month`, `region`, `tenor`, `value_date`

### IndexKind

`Fx`, `Ibor`, `Overnight`, `Price`, `code`, `members`, `parse`

### Instrument

`bond_settlement`, `bond_status`, `callable_fair_rate`, `cashflow_records`, `cms_bond_settlement`, `contract_dates`, `diagnostics`, `engine`, `exercise_boundaries`, `exercise_probabilities`, `final_payment_date`, `fixings_needed`, `float_float_report`, `grid_prices`, `implied_vol`, `latest_relevant_date`, `leg_npvs`, `legs`, `market_data_needs`, `npv`, `npv_currency`, `optionlet_greeks`, `par_rate`, `par_spread`, `product`, `settlement_delta`, `swaption_basket`, `underlying`, `with_exercise_decision`, `with_fx_barrier`, `with_hull_white_convexity`, `with_vanna_volga`

### IntradayFixing

`confidence`, `effective_at`, `published_at`, `revision`, `series`, `source`, `value`

### IntradayFixings

`at`

### Leg

`accumulation`, `bps`, `bps_by_flow`, `cashflow_records`, `coupons`, `currency`, `direction`, `group_resets`, `market_data_needs`, `npv`, `overnight_rates`, `pays`, `with_cms_fixing`, `with_collar`, `with_digital`, `with_ratchet`

### Lens

`all`, `and_`, `currency`, `excluding`, `id_prefix`, `or_`, `product`

### MarginAgreement

`basket_profile`, `basket_schedule`, `collateral_profile`, `collateral_schedule`, `profile`, `schedule`

### MarketContext

`as_of`, `base_correlation`, `basket_correlation`, `bond`, `bond_quote`, `bond_yield_vols`, `bonds`, `cap_vols`, `cms_spread_correlation`, `contents`, `copula_dof`, `counterparties`, `counterparty`, `cpi_vols`, `credit_crisis`, `credit_curve`, `credit_intensity`, `credit_vols`, `curve`, `data_source`, `dates`, `demand`, `demand_of`, `discount`, `discount_factor`, `discount_via`, `dropped_quotes`, `equity_spot`, `equity_vols`, `fetch`, `fixing`, `fixing_history`, `fixings`, `future_option_vols`, `future_price`, `fx_credit_correlation`, `fx_rate`, `fx_rate_correlation`, `fx_rate_today`, `fx_rates`, `fx_settlement`, `fx_vols`, `has`, `hull_white`, `inflation_curve`, `last_fetch`, `meetings`, `on`, `pinned_input`, `projection`, `quoted_to_upfront`, `rate_correlation`, `recipe`, `recipe_calibration_instruments`, `recipes`, `recovery_floor`, `refresh`, `repo_base`, `repo_curve`, `repo_discount`, `repo_spread`, `security`, `security_spread`, `swaption_vols`, `try_bond_quote`, `try_counterparty`, `try_credit_crisis`, `try_credit_intensity`, `try_discount`, `try_equity_spot`, `try_fixing`, `try_future_price`, `try_fx_credit_correlation`, `try_fx_rate`, `try_fx_rate_correlation`, `try_hull_white`, `try_meetings`, `try_pinned_input`, `try_projection`, `try_rate_correlation`, `try_recipe`, `try_repo_curve`, `try_repo_spread`, `try_security`, `try_security_spread`, `under`, `upfront_to_quoted`, `vols`, `with_base_correlation`, `with_basket_correlation`, `with_bond_quote`, `with_bond_yield_vols`, `with_cap_vols`, `with_cms_spread_correlation`, `with_copula_dof`, `with_counterparties`, `with_cpi_vols`, `with_credit_crisis`, `with_credit_curve`, `with_credit_intensity`, `with_credit_quotes`, `with_credit_vols`, `with_curve_helpers`, `with_data_source`, `with_discount`, `with_discount_via`, `with_equity_spot`, `with_equity_vols`, `with_fixings`, `with_flat_swaption_vol`, `with_future_option_vols`, `with_future_price`, `with_fx_credit_correlation`, `with_fx_rate_correlation`, `with_fx_rates`, `with_fx_vols`, `with_hull_white`, `with_inflation_curve`, `with_market_data`, `with_meetings`, `with_pinned_input`, `with_projection`, `with_rate_correlation`, `with_recipe_quotes`, `with_recipes_from`, `with_recovery_floor`, `with_repo_curve`, `with_repo_spread`, `with_securities`, `with_securities_from`, `with_security_spread`, `with_swaption_vols`, `with_vols`, `with_yoy_vols`, `without`, `yoy_vols`

### MarketData

`bond_quotes`, `credit`, `equity_spots`, `fixings`, `future_prices`, `fx`, `fx_vols`, `strips`

### MarketKind

`BaseCorrelation`, `BasketCorrelation`, `BondQuote`, `BondYieldVol`, `CapVol`, `CmsSpreadCorrelation`, `CopulaDof`, `CpiInflationVol`, `Credit`, `CreditVol`, `Discount`, `EquitySpot`, `EquityVol`, `Fixing`, `FutureOptionVol`, `FuturePrice`, `Fx`, `FxVol`, `Inflation`, `Projection`, `Recovery`, `RecoveryFloor`, `Repo`, `Security`, `SecuritySpread`, `SwaptionVol`, `Watched`, `YoyInflationVol`, `code`, `members`, `parse`

### MissingFixingError

`key`, `kind`

### MissingFxRateError

`key`, `kind`

### MissingMarketInputError

`key`, `kind`, `trade`

### Portfolio

`attach_market`, `books`, `by`, `consolidated`, `explain_pnl`, `fetch_market_data`, `financing_report`, `market_context`, `matching`, `refresh_market_data`, `report`, `reporting_in`

### RecipeAsk

`as_of`, `keys`

### Records

`column_kinds`, `columns`, `one`, `to_csv`, `to_dict`, `to_map`, `to_pandas`, `to_polars`, `to_records`, `to_rows`, `where`

### RiskFrame

`financing_risk`, `npv`, `read`, `risk`, `valuation_date`

### RiskPool

`risk_on`

### Scenario

`bucket`, `holding_outrights`, `label`, `parallel`, `shift`, `slope`, `tent`

### SecurityAnswer

`bond_quotes`, `securities`

### SecurityAsk

`ids`, `names_as_of`, `quotes_as_of`

### Selector

`axis`, `code`, `credit`, `credit_quotes`, `discount`, `future_price`, `fx`, `fx_butterfly`, `fx_risk_reversal`, `fx_vol`, `inflation`, `parse`, `projection`, `rate_quotes`, `repo`, `security_spread`

### SnapshotError

`gaps`

### Template

`amortising_cms_rate_bond`, `calendar`, `catastrophe_bond`, `cms_rate_bond`, `code`, `conventions`, `convertible_bond`, `cross_currency_legs`, `cross_currency_swap`, `family`, `float_float_swap`, `float_float_swaption`, `forward_rate_agreement`, `generic_bond`, `last_trading_day`, `money_market`, `multiple_reset_swap`, `ndf`, `ndo`, `nds`, `nonstandard_swap`, `nonstandard_swaption`, `periodic_cpi_swap`, `rate_future`, `rate_future_contract`, `reference_period`, `repo`, `securities_loan`, `spot_date`, `spot_lag`, `swap`, `tenor_basis_swap`, `tick_size`, `tri_party_repo`, `vanilla_swap`, `vol_dates`, `vol_locator`, `vol_quotes`, `with_business_day_convention`, `with_calendar`, `with_csa`, `with_date_generation`, `with_float_payment_calendar`, `with_float_payment_convention`, `with_float_payment_lag`, `with_initial_exchange`, `with_leg_conventions`, `with_leg_fx`, `with_leg_index`, `with_meeting_node`, `with_payment_convention`, `with_payment_lag`, `with_quoted_leg`, `with_resetting_leg`, `with_roll_convention`, `with_rounding_precision`, `with_settlement_currency`, `with_spot_lag`, `with_spread`, `with_spread_compounding`, `zero_coupon_swap`

### Trade

`id`, `instrument`, `lifecycle`, `quantity`

### TradeLifecycle

`at`, `events`, `extend_repo`, `original_quantity`, `reprice_repo`, `reset_trs`, `roll_repo`, `unwind`, `unwind_at_market`

### WrongWayRisk

`conditional`, `cva_change`, `independent`, `marginal_survival`

## bonds

`BondFutureAnalysis`, `BondFutureOptionDiagnostics`, `BondMeasure`, `BondOptionDiagnostics`, `BondSpec`, `BondStrikeKind`, `CallKind`, `CouponDiscounting`, `CouponType`, `DeliverableAnalysis`, `LatticeMoments`, `MarketBond`, `PriceBasis`, `QuoteUnits`, `RepoMargin`, `RepoTier`, `StreetYieldConvention`, `YieldConvention`, `YieldMoments`, `ZeroCouponQuotes`, `callable_oas`, `clean_price_at_oas`, `convertible_risk`, `effective_risk`, `forward_price`, `frn_discount_margin`, `frn_simple_margin`, `frn_spread_duration`, `future_analysis`, `mortgage_bond_equivalent_yield`, `mortgage_burnout`, `mortgage_cashflows`, `mortgage_monthly_yield`, `mortgage_oas`, `mortgage_oas_risk`, `mortgage_price`, `mortgage_price_at_oas`, `mortgage_sifma_price`, `mortgage_sifma_yield`, `mortgage_wal`, `mortgage_yield`, `note_dirty_price`, `note_z_spread`, `package_par_rate`, `package_value`, `pik_accreted_face`, `pik_accreted_redemption`, `pik_capitalisations`, `pv_weighted_time`, `readings`, `reallocate_repo`, `repo_margin`, `repo_margin_call`, `settlement_date`, `spread_over_curve`, `substitute_repo_collateral`, `terminate_repo`, `tri_party_allocation`, `trs_fair_margin`, `trs_funding`, `trs_settlement_fixings`, `yield_convention_status`, `yield_to_call`, `yield_to_maturity_scenario`, `yield_to_worst`, `z_spread`, `zero_coupon_quotes`

### bonds.BondFutureAnalysis

`ctd`, `ctd_index`, `rows`, `theoretical_price`

### bonds.BondFutureOptionDiagnostics

`critical_price`, `discount`, `early_exercise`, `european`, `futures_price`, `time`, `vol`, `vol_convention`

### bonds.BondMeasure

`CleanPrice`, `DirtyPrice`, `Spread`, `Yield`, `code`, `members`, `parse`

### bonds.BondOptionDiagnostics

`accrued_at_exercise`, `dirty_strike`, `expiry_years`, `forward_dirty`, `forward_duration`, `forward_yield`, `price_vol`, `yield_vol`

### bonds.BondSpec

`accrual_roll`, `aliases`, `calls`, `coupon`, `coupon_steps`, `currency`, `day_count`, `face`, `first_coupon`, `frequency`, `identifier`, `issue`, `linker`, `maturity`, `of`, `penultimate_coupon`, `sinking`, `switch`, `to_bond`, `to_linker`

### bonds.BondStrikeKind

`Clean`, `Dirty`, `Yield`, `code`, `members`, `parse`

### bonds.CallKind

`Call`, `Put`, `code`, `members`, `parse`

### bonds.CouponDiscounting

`Csa`, `Repo`, `code`, `members`, `parse`

### bonds.CouponType

`Fixed`, `Float`, `Struct`, `code`, `members`, `parse`

### bonds.DeliverableAnalysis

`basis`, `carry_tier`, `conversion_factor`, `forward_clean`, `implied_repo`, `interim_coupons`, `key`, `net_basis`, `repo_day_count`, `spot_clean`

### bonds.LatticeMoments

`clean_price`, `effective_convexity`, `effective_duration`, `effective_dv01`, `first`, `second`

### bonds.MarketBond

`accrued`, `as_of`, `asset_swap_spread`, `bond`, `call_date`, `clean`, `convexity`, `dirty`, `dv01`, `i_spread`, `identifier`, `index_ratio`, `macaulay_duration`, `market`, `modified_duration`, `nominal_accrued`, `nominal_dirty`, `quoted_yield`, `readings`, `settlement`, `spec`, `with_price`, `yield_to_call`, `yield_to_maturity`, `yield_to_worst`, `z_spread`

### bonds.PriceBasis

`Clean`, `Dirty`, `code`, `members`, `parse`

### bonds.QuoteUnits

`Amount`, `BasisPoints`, `PercentOfPar`, `code`, `members`, `parse`

### bonds.RepoMargin

`collateral_value`, `excess`, `exposure`, `haircut`, `required`

### bonds.RepoTier

`Currency`, `Group`, `Security`, `code`, `members`, `parse`

### bonds.StreetYieldConvention

`DeGovt`, `Default`, `UkGilt`, `UsStreet`, `code`, `members`, `parse`

### bonds.YieldConvention

`Annual`, `Continuous`, `DeGovt`, `Default`, `Ise`, `JapaneseSimple`, `Monthly`, `Quarterly`, `SemiAnnual`, `Simple`, `UkGilt`, `UsStreet`, `code`, `members`, `parse`

### bonds.YieldMoments

`convexity`, `dirty_price`, `dv01`, `first`, `modified_duration`, `money_duration`, `money_dv01`, `second`, `yield_sensitivity`

### bonds.ZeroCouponQuotes

`bond_equivalent_yield`, `discount_yield`, `money_market_yield`, `quoted_yield`, `unit_price`

## calibration

`CalibratedBaseCorrelation`, `CalibratedInflation`, `CalibratedSurvival`, `Calibration`, `CalibrationInstrument`, `HullWhiteFit`, `JacobianEngine`, `JointCalibration`, `Overlap`, `QuoteKind`, `Role`, `SigmaShape`, `SmoothedCalibration`, `Tolerance`, `base_correlation`, `bond_calibration_instrument`, `cross_currency`, `cross_currency_calibration_instruments`, `curve`, `helpers`, `hull_white`, `hull_white_joint`, `hull_white_pinned`, `hull_white_strip`, `inflation`, `joint_curves`, `par_calibration_instruments`, `smoothed_curve`, `survival`, `survival_density`

### calibration.CalibratedBaseCorrelation

`curve`, `solves`

### calibration.CalibratedInflation

`calibration_instruments`, `curve`, `jacobian`, `solves`

### calibration.CalibratedSurvival

`calibration_instruments`, `cds_config`, `curve`, `jacobian`, `solves`

### calibration.Calibration

`calibration_instruments`, `curve`, `interpolation`, `jacobian`, `jacobian_engine`, `solves`, `sweeps`

### calibration.CalibrationInstrument

`instrument`, `kind`, `label`, `par`, `pillar`, `priced`, `quote`, `spread`, `tenor`, `upfront`

### calibration.HullWhiteFit

`currency`, `evaluations`, `fits`, `mean_reversion`, `quote_sensitivities`, `shape`, `sigma`, `surface_points`

### calibration.JacobianEngine

`Lanes`, `code`, `sweeps`

### calibration.JointCalibration

`curve`, `curves`, `iterations`, `residual`

### calibration.Overlap

`Allow`, `Refuse`, `Trim`, `code`, `members`, `parse`

### calibration.QuoteKind

`Par`, `Spread`, `code`, `money_per_quote`, `settlement`

### calibration.Role

`Basis`, `Deposit`, `FixedFloatXccy`, `Futures`, `FxSwaps`, `Ndf`, `Nds`, `ParSwaps`, `PolicyPath`, `TenorBasis`, `code`, `members`, `parse`

### calibration.SigmaShape

`Flat`, `Piecewise`, `code`, `members`, `parse`

### calibration.SmoothedCalibration

`curve`, `iterations`, `residuals`, `roughness`, `smoothness`

### calibration.Tolerance

`max_backtracks`, `max_iterations`, `max_sweeps`, `residual`, `step`

## credit

`AccrualBias`, `AccrualOnDefault`, `CdsDiagnostics`, `CdsOptionValue`, `CreditIndexFamily`, `CreditLinkedSwapDiagnostics`, `CreditQuoteKind`, `DefaultPaymentTime`, `DocClause`, `ForwardsInCouponPeriod`, `GapCharge`, `IndexIntrinsic`, `IndexSettlement`, `IndexSkew`, `IsdaCdsConfig`, `LegRole`, `NoteComponents`, `NumericalFix`, `ProtectionSide`, `Seniority`, `SettlementDateFlows`, `SimulatedGap`, `TrancheSettlement`, `after_credit_event`, `basket_survival_probability`, `cds_jump_to_default`, `cds_option_implied_vol`, `cds_option_value`, `expected_tranche_loss`, `index_intrinsic`, `index_skew`, `note_components`, `on_the_run`, `premium_contract`, `repack_gap`, `risky_value`, `series_maturity`, `series_roll`, `simulate_repack_gap`, `simulate_repack_gap_risk`, `tranche_correlation_risk`

### credit.AccrualBias

`HalfDay`, `NoBias`, `code`, `members`, `parse`

### credit.AccrualOnDefault

`Halfway`, `NoAccrual`, `Proportional`, `code`, `members`, `parse`

### credit.CdsDiagnostics

`accrual`, `annuity`, `cds_config`, `npv`, `premium`, `protection`, `rebate`, `upfront`

### credit.CdsOptionValue

`annuity`, `forward`, `npv`

### credit.CreditIndexFamily

`CdxNaHy`, `CdxNaIg`, `ItraxxEurope`, `ItraxxXover`, `code`, `members`, `parse`

### credit.CreditLinkedSwapDiagnostics

`contingent`, `contingent_accrual`, `default_payments`, `independent`, `npv`, `recovery_payments`

### credit.CreditQuoteKind

`Quoted`, `Spread`, `Upfront`, `code`, `members`, `parse`

### credit.DefaultPaymentTime

`AtDefault`, `AtMaturity`, `AtPeriodEnd`, `code`, `members`, `parse`

### credit.DocClause

`CR14`, `MM14`, `MR14`, `XR14`, `code`, `members`, `parse`

### credit.ForwardsInCouponPeriod

`Flat`, `Piecewise`, `code`, `members`, `parse`

### credit.GapCharge

`charge`, `records`

### credit.IndexIntrinsic

`npv`, `spread`

### credit.IndexSettlement

`accrued`, `entity`, `event_date`, `protection`

### credit.IndexSkew

`adjust`, `adjusted_market`, `segments`

### credit.IsdaCdsConfig

`accrual_bias`, `forwards_in_coupon_period`, `half_day_flat`, `helixio_default`, `no_bias_flat`, `no_bias_piecewise`, `numerical_fix`, `settlement_date_flows`

### credit.LegRole

`Contingent`, `Default`, `Independent`, `Recovery`, `code`, `members`, `parse`

### credit.NoteComponents

`coupons`, `recovery`, `redemption`

### credit.NumericalFix

`Automatic`, `NoFix`, `Taylor`, `code`, `members`, `parse`

### credit.ProtectionSide

`Buyer`, `Seller`, `code`, `members`, `parse`

### credit.Seniority

`Other`, `SeniorLossAbsorbingCapacity`, `SeniorSec`, `SeniorUnSec`, `SubLowerTier2`, `SubTier1`, `SubTier2`, `SubTier3`, `code`, `members`, `parse`

### credit.SettlementDateFlows

`Exclude`, `Include`, `code`, `members`, `parse`

### credit.SimulatedGap

`charge`, `legs`, `profile`, `standard_error`

### credit.TrancheSettlement

`accrued`, `attach`, `detach`, `entity`, `event_date`, `protection`, `write_down`

## curves

`BaseCorrelation`, `BondFitRow`, `CmsSpreadCorrelationCurve`, `Compounding`, `CurveRecipe`, `DiscountCurve`, `FitWeights`, `FittedFormKind`, `InflationCurve`, `Interpolation`, `LevelInterpolation`, `RecipeSpec`, `RepoSpreadCurve`, `SpreadCurve`, `SurvivalCurve`, `fit_bond_curve`, `locator`, `yield_at`

### curves.BaseCorrelation

`correlation`, `flat`

### curves.BondFitRow

`market_clean`, `maturity`, `model_clean`, `yield_misfit`

### curves.CmsSpreadCorrelationCurve

`correlation`, `expiries`, `flat`, `is_flat`, `is_surface`, `parameters`, `with_strikes`

### curves.Compounding

`Compounded`, `Continuous`, `Simple`, `code`, `members`, `parse`

### curves.CurveRecipe

`currency`, `discount_segments`, `discount_via`, `is_fx_implied`, `overlap`, `own_strip`, `projection_indices`, `telescopes`, `windows`

### curves.DiscountCurve

`discount`, `flat`, `forward_rate`, `from_zero_rates`, `fx_implied`, `interpolation`, `knot_tags`, `long_interpolation`, `natural`, `nodes`, `parameter_count`, `rate_day_count`, `rebased`, `step_forward`, `with_spread`, `with_ultimate_forward`, `with_zero_spread`, `zero_rate`

### curves.FitWeights

`Equal`, `InverseDuration`, `code`, `members`, `parse`

### curves.FittedFormKind

`CubicBSplines`, `ExponentialSplines`, `NelsonSiegel`, `Svensson`, `code`, `members`, `parse`

### curves.InflationCurve

`index_level`

### curves.Interpolation

`Akima`, `BackwardFlat`, `ForwardFlat`, `Kruger`, `KrugerZero`, `LinearZero`, `LogLinear`, `MonotoneConvex`, `MonotoneCubic`, `MonotonicNaturalCubic`, `NaturalCubic`, `NotAKnotCubic`, `anchored_linear_zero`, `clamped_cubic`, `code`, `members`, `parse`, `read_log_df`, `tension_spline`

### curves.LevelInterpolation

`Linear`, `LogLinear`, `code`, `members`, `parse`

### curves.RecipeSpec

`key`, `of`, `overlap`, `to_recipe`

### curves.RepoSpreadCurve

`day_count`, `from_term_rates`, `pillars`, `reference_date`, `spread`

### curves.SpreadCurve

`discount`, `flat`, `pillars`, `reference_date`, `spread`

### curves.SurvivalCurve

`default_density`, `density_at`, `flat_hazard`, `hazard_rate`, `survival`

## dates

`BusinessDayConvention`, `CalendarSpec`, `CentralBank`, `DateGenerationRule`, `DayCountFraction`, `DayOfWeek`, `DayType`, `Frequency`, `ImmCycle`, `JointCalendarRule`, `MeetingSchedule`, `Period`, `PeriodUnit`, `RollConvention`, `Schedule`, `StubPeriodType`, `TurnPeriod`, `add_period`, `cds_standard_maturity`, `imm_code_of`, `imm_code_to_dates`, `imm_date`, `ingest_calendars`, `ingested_calendars`, `is_imm_date`, `lagged_observation`, `last_day_of_month`, `meeting_dates`, `next_cds_imm_date`, `next_imm_date`, `next_weekday`, `nth_weekday`, `parse_forward_tenor`, `prior_cds_imm_date`, `prior_imm_date`, `registered_calendars`, `roll`, `schedule`, `turn_dates`

### dates.BusinessDayConvention

`Following`, `HalfMonthModifiedFollowing`, `ModifiedFollowing`, `ModifiedPreceding`, `Nearest`, `Preceding`, `Unadjusted`, `code`, `members`, `parse`

### dates.CalendarSpec

`code`, `holidays`

### dates.CentralBank

`Boe`, `Ecb`, `Fed`, `code`, `members`, `parse`

### dates.DateGenerationRule

`Backward`, `Cds`, `Forward`, `code`, `members`, `parse`

### dates.DayCountFraction

`Act360`, `Act360Inclusive`, `Act364`, `Act36525`, `Act36525Inclusive`, `Act365Fixed`, `Act366`, `Act366Inclusive`, `ActActAfb`, `ActActIcma`, `ActActIsda`, `Bus252`, `Nl365`, `OneInclusive`, `OnePerPeriod`, `Simple`, `Thirty360`, `Thirty360Italian`, `Thirty360Us`, `Thirty365`, `ThirtyE360`, `ThirtyE360Isda`, `canadian_accruals`, `canadian_year_fraction`, `code`, `days_between`, `days_between_with_calendar`, `days_between_with_context`, `members`, `parse`, `year_fraction`, `year_fraction_to_date`, `year_fraction_with_calendar`, `year_fraction_with_context`

### dates.DayOfWeek

`Friday`, `Monday`, `Saturday`, `Sunday`, `Thursday`, `Tuesday`, `Wednesday`, `code`, `members`, `parse`

### dates.DayType

`Business`, `Calendar`, `code`, `members`, `parse`

### dates.Frequency

`Annual`, `BiMonthly`, `Daily`, `Monthly`, `Once`, `Quarterly`, `SemiAnnual`, `Weekly`, `code`, `members`, `parse`

### dates.ImmCycle

`Monthly`, `Quarterly`, `code`, `members`, `parse`

### dates.JointCalendarRule

`JoinBusinessDays`, `JoinHolidays`, `code`, `members`, `parse`

### dates.MeetingSchedule

`bank`, `decisions`, `effective_dates`, `seeded`

### dates.Period

`in_days`, `in_months`, `multiplier`, `normalize`, `parse`, `unit`

### dates.PeriodUnit

`Day`, `Month`, `Term`, `Week`, `Year`, `code`, `members`, `parse`

### dates.RollConvention

`Eom`, `Frn`, `Imm`, `ImmTwentieth`, `Unadjusted`, `code`, `day`, `members`, `parse`

### dates.Schedule

`dates`, `from_dates`, `payment_dates`, `periods`

### dates.StubPeriodType

`LongFinal`, `LongInitial`, `ShortFinal`, `ShortInitial`, `code`, `members`, `parse`

### dates.TurnPeriod

`QuarterEnd`, `YearEnd`, `code`, `members`, `parse`

## fpml

`FpmlBook`, `FpmlTrade`, `ReferenceKind`, `StatedCashflow`, `complete`, `read`, `read_all`

### fpml.FpmlBook

`book`, `refusals`

### fpml.FpmlTrade

`cashflows_match_parameters`, `components`, `counterparty`, `id`, `instrument`, `leg_of_stream`, `reporting_party`, `stated_cashflows`, `stream_instrument`, `trade_date`, `underlying`

### fpml.ReferenceKind

`Counterparty`, `CreditReference`, `Security`, `code`, `members`, `parse`

### fpml.StatedCashflow

`accrual_end`, `accrual_start`, `fixing_dates`, `notional`, `payment_date`, `stream`

## fx

`FxOptionDiagnostics`, `conventional_pair`

### fx.FxOptionDiagnostics

`delta`, `expiry_years`, `forward`, `strike`, `vol`

## legs

`AccrualCompounding`, `AnyCoupon`, `Direction`, `FixingWindowRule`, `IborProjection`, `OvernightSpreadCompounding`, `ResetCompounding`, `StubRule`, `accumulated_fixed_leg`, `accumulated_float_leg`, `cms_coupon`, `cms_coupons`, `cms_leg`, `cms_spread_coupon`, `cms_spread_coupons`, `cms_spread_leg`, `cpi_coupon`, `cpi_coupons`, `cpi_leg`, `cpi_redemption`, `fixed_rate_coupon`, `fixed_rate_coupons`, `fixed_rate_leg`, `ibor_coupon`, `ibor_coupons`, `ibor_leg`, `multi_reset_coupon`, `multi_reset_coupons`, `multi_reset_leg`, `overnight_coupon`, `overnight_coupons`, `overnight_leg`, `range_accrual_coupon`, `range_accrual_coupons`, `range_accrual_leg`, `redemption`, `yoy_inflation_coupon`, `yoy_inflation_coupons`, `yoy_inflation_leg`

### legs.AccrualCompounding

`Compounded`, `Continuous`, `Simple`, `code`, `members`, `parse`

### legs.AnyCoupon

`accrual_end`, `accrual_start`, `amount`, `contract_rate`, `currency`, `day_count`, `fixing_date`, `kind`, `notional`, `payment_date`, `year_fraction`

### legs.Direction

`Pay`, `Receive`, `code`, `members`, `parse`

### legs.FixingWindowRule

`IndexTenor`, `ValueDates`, `code`, `members`, `parse`

### legs.IborProjection

`AccrualPeriod`, `IndexTenor`, `code`, `members`, `parse`

### legs.OvernightSpreadCompounding

`Daily`, `Simple`, `code`, `members`, `parse`

### legs.ResetCompounding

`Averaged`, `Flat`, `SpreadExclusive`, `Straight`, `code`, `members`, `parse`

### legs.StubRule

`IndexTenor`, `OwnAccrual`, `code`, `interpolated`, `members`, `parse`

## linker

`AnbimaQuote`, `LinkerConvention`, `LinkerInvoice`, `MonthObservation`, `anbima_nominal_value`, `anbima_price_from_real_yield`, `anbima_real_yield_from_price`, `australian_coupon_factor`, `australian_indexation_factor`, `australian_price_from_real_yield`, `australian_real_yield_from_price`, `index_ratio`, `invoice`, `real_price_from_real_yield`, `real_yield_from_real_price`, `reference_index`, `street_index_ratio`, `uk_money_accrued`, `uk_money_dirty_price_from_real_yield`, `uk_money_yield_from_real_yield`, `uk_real_yield_from_money_dirty_price`, `uk_real_yield_from_money_yield`

### linker.AnbimaQuote

`cotacao`, `parcels`, `unit_price`

### linker.LinkerConvention

`AnbimaBus252`, `AustralianKt`, `CanadianRrb`, `UkDmo`, `UsTipsReal`, `code`, `members`, `parse`

### linker.LinkerInvoice

`accrued`, `clean`, `dirty`, `index_ratio`

### linker.MonthObservation

`DailyInterpolated`, `Flat`, `code`, `members`, `parse`

## models

`BermudanPortfolio`, `Gaussian2`, `HullWhite`, `HullWhiteLattice`, `bachelier`, `bermudan_convergence`, `bermudan_cross_risk`, `bermudan_gaussian`, `bermudan_quote_risk`, `black76`, `black76_implied_vol`, `compounded_oas`, `coupon_bond_option`, `discount_bond_affine`, `fx_path_risk`, `instantaneous_forward`, `inv_norm_cdf`, `least_squares_mc`, `norm_cdf`, `payer_swaption`, `ratchet_rates`, `receiver_swaption`, `risk_coordinates`, `sigma_from_price`, `strip_from_callable`, `zero_bond_option`

### models.BermudanPortfolio

`exercise_regions`, `n_steps`, `npv`, `prices`

### models.Gaussian2

`bermudan_lsm`, `ratchet_swap`

### models.HullWhite

`b`, `bond_option_vol`, `compounded_convexity_exponent`, `convexity_exponent`, `drift_convexity`, `integrated_variance`, `mean_reversion`, `sigma`, `variance`

### models.HullWhiteLattice

`dates`, `discount_bond`, `levels`, `n_steps`, `node_rate`, `step_of`, `times`

## products

`Amortisation`, `AssetSwapKind`, `BarrierAction`, `BarrierKind`, `BasketMethod`, `BondFuture`, `BondOptionEngine`, `CallableBy`, `CapFloorKind`, `CdsOptionStyle`, `CdsStrikeType`, `CmeMaturityRounding`, `CouponTreatment`, `CryptoOption`, `CurveReading`, `ExerciseStyle`, `FixedRateBond`, `FundingDiscounting`, `FundingValuation`, `FuturesExchange`, `IndexInterpolation`, `InflationReceives`, `InversePerpetual`, `LinearPerpetual`, `ListedOption`, `LoanCollateral`, `LoanSide`, `MeetingNode`, `MoneyMarketDirection`, `MoneyMarketKind`, `OptionKind`, `OptionPackage`, `PackageLeg`, `PerpetualDefinition`, `PerpetualDefinitions`, `Position`, `PremiumStyle`, `ProductBuilder`, `ProductKind`, `QuantoPerpetual`, `ReinvestmentHorizon`, `RepackEngine`, `RepackRole`, `RepoSide`, `RepoValuation`, `Side`, `SpotPair`, `SwaptionEngine`, `SwaptionSettlement`, `TermEvidence`, `TotalReturnSide`, `TrsCouponTreatment`, `TrsFunding`, `ValuationTrigger`, `amortising_cms_rate_bond`, `asset_swap`, `basket_option`, `bermudan_swaption`, `bond_basket_total_return_swap`, `bond_forward`, `bond_future`, `bond_future_option`, `bond_future_option_from_template`, `bond_future_position`, `bond_option`, `bond_total_return_swap`, `callable_bond`, `callable_money_market`, `callable_swap`, `catastrophe_bond`, `cdo_tranche`, `cme_conversion_factor`, `cms_rate_bond`, `cms_swap`, `convertible_bond`, `credit_default_swap`, `credit_default_swap_option`, `credit_linked_money_market`, `credit_linked_note`, `credit_linked_swap`, `curve_pin`, `equity_basket_total_return_swap`, `equity_option`, `equity_total_return_swap`, `eurex_btp_conversion_factor`, `eurex_chf_conversion_factor`, `eurex_conversion_factor`, `european_swaption`, `fee`, `fixed_rate_bond`, `float_float_swap`, `float_float_swaption_on`, `floating_rate_note`, `fx_digital`, `fx_forward`, `fx_geometric_asian`, `fx_option`, `fx_quanto`, `fx_swap`, `generic_bond`, `ice_gilt_conversion_factor`, `index_credit_default_swap`, `inflation_linked_bond`, `interest_rate_cap_floor`, `lattice_convertible`, `listed_future_id`, `meeting_ois`, `money_market`, `mortgage_pool`, `mortgage_scenario`, `multiple_reset_swap`, `nonstandard_swap`, `nonstandard_swaption`, `nth_to_default_swap`, `payment_in_kind_bond`, `periodic_cpi_swap`, `repack_note`, `scheduled_callable_swap`, `straddle`, `structured_note`, `swap_from_legs`, `vanilla_swap`, `weekly_bond_future_option_from_template`, `yoy_inflation_cap_floor`, `yoy_inflation_swap`, `zero_coupon_bond`, `zero_coupon_inflation_cap_floor`, `zero_coupon_inflation_swap`

### products.Amortisation

`Annuity`, `StraightLine`, `code`, `members`, `parse`

### products.AssetSwapKind

`ParPar`, `Proceeds`, `code`, `members`, `parse`

### products.BarrierAction

`KnockIn`, `KnockOut`, `code`, `members`, `parse`

### products.BarrierKind

`DownIn`, `DownOut`, `UpIn`, `UpOut`, `code`, `members`, `parse`

### products.BasketMethod

`DeltaGamma`, `Naive`, `code`, `members`, `parse`

### products.BondFuture

`delivery`, `keys`

### products.BondOptionEngine

`HullWhite`, `YieldVol`, `code`, `members`, `parse`

### products.CallableBy

`Counterparty`, `Holder`, `code`, `members`, `parse`

### products.CapFloorKind

`Cap`, `Floor`, `code`, `members`, `parse`

### products.CdsOptionStyle

`FrontEndProtection`, `Index`, `SingleName`, `code`, `members`, `parse`

### products.CdsStrikeType

`Price`, `Spread`, `code`, `members`, `parse`

### products.CmeMaturityRounding

`Month`, `Quarter`, `code`, `members`, `parse`

### products.CouponTreatment

`BuySellBack`, `Classic`, `code`, `members`, `parse`

### products.CryptoOption

`expiry`, `index`, `kind`, `multiplier`, `premium_currency`, `settlement_currency`, `strike`, `trading_cutoff`, `underlying`

### products.CurveReading

`DiscountFactor`, `ZeroRate`, `code`, `members`, `parse`

### products.ExerciseStyle

`American`, `Bermudan`, `European`, `code`, `members`, `parse`

### products.FixedRateBond

`accrued`, `cashflow_records`, `convexity`, `coupon`, `currency`, `current_face`, `dv01`, `ex_div_date`, `face`, `flows`, `forgone_coupon_date`, `instrument`, `is_amortising`, `is_ex_div`, `issued_by`, `macaulay_duration`, `maturity`, `modified_duration`, `money_duration`, `money_dv01`, `npv`, `outstanding_fraction`, `payment_date`, `per_current_face`, `per_original_face`, `price`, `settlement_date`, `with_accrual_adjustment`, `with_amortisation`, `with_end_of_month`, `with_ex_div`, `with_first_coupon`, `with_payment_calendar`, `with_penultimate_coupon`, `with_settlement_lag`, `yield_`, `yield_moments`

### products.FundingDiscounting

`Csa`, `Repo`, `code`, `members`, `parse`

### products.FundingValuation

`Accrual`, `Mtm`, `code`, `members`, `parse`

### products.FuturesExchange

`Cbot`, `Cme`, `Eurex`, `Ice`, `code`, `members`, `parse`

### products.IndexInterpolation

`Interpolated`, `Month`, `code`, `members`, `parse`

### products.InflationReceives

`Fixed`, `Inflation`, `code`, `members`, `parse`

### products.InversePerpetual

`check_quantity`, `multiplier`, `notional`, `quantity_increment`, `quote`, `underlying`

### products.LinearPerpetual

`check_quantity`, `multiplier`, `notional`, `quantity_increment`, `quote`, `settlement`, `underlying`

### products.ListedOption

`delta`, `expiry`, `expiry_years`, `kind`, `model_price`, `multiplier`, `notional`, `quote`, `strike`, `underlying`

### products.LoanCollateral

`Cash`, `Securities`, `code`, `members`, `parse`

### products.LoanSide

`Borrow`, `Lend`, `code`, `members`, `parse`

### products.MeetingNode

`PaymentDate`, `WindowEnd`, `code`, `members`, `parse`

### products.MoneyMarketDirection

`Borrow`, `Lend`, `code`, `members`, `parse`

### products.MoneyMarketKind

`Deposit`, `Loan`, `code`, `members`, `parse`

### products.OptionKind

`Call`, `Put`, `code`, `members`, `parse`

### products.OptionPackage

`butterfly`, `calendar`, `condor`, `covered_call`, `legs`, `protective_put`, `risk_reversal`, `settlement`, `straddle`, `strangle`, `synthetic_future`, `underlyings`, `value`, `vertical`

### products.PackageLeg

`contract`, `quantity`, `value`

### products.PerpetualDefinition

`collateral`, `contract`, `effective_from`, `effective_to`, `evidence`, `funding_interval_hours`, `funding_policy`, `index_source`, `instrument`, `mark_source`, `risk_universe`, `trading_calendar`, `unresolved`, `venue`

### products.PerpetualDefinitions

`in_force`

### products.Position

`Long`, `Short`, `code`, `members`, `parse`

### products.PremiumStyle

`FuturesStyle`, `Paid`, `code`, `members`, `parse`

### products.ProductBuilder

`at_par`, `build`, `with_counterparty`, `with_csa`, `with_discount_key`, `with_fixed_rate`, `with_maturity`, `with_notional`, `with_rounding_precision`, `with_side`, `with_spread`, `with_spread_compounding`, `with_termination`

### products.ProductKind

`AssetSwap`, `BasketOption`, `BermudanSwaption`, `BondForward`, `BondFutureOption`, `BondFuturePosition`, `BondOption`, `BondTotalReturnSwap`, `CallableBond`, `CallableMoneyMarket`, `CallableSwap`, `CatastropheBond`, `CdoTranche`, `CmsSwap`, `ConfiguredCds`, `ConvertibleBond`, `CreditDefaultSwap`, `CreditDefaultSwapOption`, `CreditLinkedMoneyMarket`, `CreditLinkedNote`, `CreditLinkedSwap`, `CrossCurrencyAssetSwap`, `CrossCurrencySwap`, `CurvePin`, `EquityOption`, `EquityTotalReturnSwap`, `EuropeanSwaption`, `Fee`, `FloatFloatSwaption`, `FloatingRateNote`, `ForwardRateAgreement`, `FxExotic`, `FxForward`, `FxOption`, `FxSwap`, `IndexCreditDefaultSwap`, `InflationLinkedBond`, `InterestRateCapFloor`, `LatticeConvertible`, `MoneyMarket`, `MortgagePool`, `NthToDefaultSwap`, `OpenRepo`, `OvernightIndexedSwap`, `PaymentInKindBond`, `RateFuture`, `RepackNote`, `Repo`, `SecuritiesLoan`, `Straddle`, `StructuredNote`, `TenorBasisSwap`, `TriPartyRepo`, `VanillaSwap`, `YoyInflationCapFloor`, `YoyInflationSwap`, `ZeroCouponBond`, `ZeroCouponInflationCapFloor`, `ZeroCouponInflationSwap`, `ZeroCouponSwap`, `code`, `members`, `parse`

### products.QuantoPerpetual

`check_quantity`, `conversion_rate`, `multiplier`, `notional`, `quantity_increment`, `quote`, `settlement`, `underlying`

### products.ReinvestmentHorizon

`Maturity`, `NextReset`, `code`, `members`, `parse`

### products.RepackEngine

`Correlated`, `Independent`, `code`, `members`, `parse`

### products.RepackRole

`Noteholder`, `SwapCounterparty`, `code`, `members`, `parse`

### products.RepoSide

`Repo`, `Reverse`, `code`, `members`, `parse`

### products.RepoValuation

`Accrual`, `NetCash`, `OutstandingCash`, `code`, `members`, `parse`

### products.Side

`Payer`, `Receiver`, `code`, `members`, `parse`

### products.SpotPair

`base`, `quote`

### products.SwaptionEngine

`HullWhite`, `Surface`, `code`, `members`, `parse`

### products.SwaptionSettlement

`Cash`, `Physical`, `code`, `members`, `parse`

### products.TermEvidence

`read_at`, `source`, `term`, `value`

### products.TotalReturnSide

`Payer`, `Receiver`, `code`, `members`, `parse`

### products.TrsCouponTreatment

`Deferred`, `Paid`, `Reinvested`, `code`, `members`, `parse`

### products.TrsFunding

`FullyFunded`, `PartiallyFunded`, `code`, `members`, `parse`

### products.ValuationTrigger

`level`, `liquidation_lag_days`, `monitoring`

## rates

`cms_coupon_rate`, `cms_option`, `cms_rate`, `cms_spread_coupon_rate`, `cms_spread_option`, `fair_forward_rate`, `fra_settlement`, `futures_convexity`, `futures_price`, `hull_white_convexity_bias`

## qad

`QadScalar`, `cos`, `derivative`, `directional_derivative`, `exponential`, `gradient`, `hessian`, `hessian_vector_product`, `jacobian`, `ln`, `normal_cdf`, `normal_density`, `normal_quantile`, `second_derivative`, `sin`, `sqrt`, `value_and_gradient`

## risk

`AccountMargin`, `AccountMarginRules`, `Aggregation`, `AssetClass`, `Axis`, `Basis`, `BookLevel`, `CarryRollLeg`, `CarryRollReport`, `CloseoutAssumption`, `CollateralBalance`, `CollateralRule`, `CryptoOptionLedger`, `DeltaHedgeReport`, `Dimension`, `EffectiveManager`, `ExplainReport`, `FeePayment`, `ForwardRules`, `FundingAccrual`, `FundingIndex`, `FundingPayment`, `FundingPolicy`, `FundingRate`, `HedgeAttribution`, `HedgePnl`, `ImpactNotional`, `ImpactPrices`, `IntradayPnl`, `LedgerEvent`, `LegExecution`, `LegObservation`, `LiquidationBoundary`, `ListedOptionGreeks`, `ManagerAssignment`, `MarginAccount`, `MarginBucket`, `MarginCollateral`, `MarginComparison`, `MarginManager`, `MarginOption`, `MarginPerpetual`, `MarginRate`, `MarginRulebook`, `MarginScenario`, `MarginSnapshot`, `MarginStress`, `MarginVolShock`, `MarkComparison`, `MarkObservation`, `MarkPrice`, `MarkProfile`, `Measure`, `NPV`, `OpenOrder`, `OptionDiscountRules`, `OptionMarket`, `OptionSettlement`, `OrderBook`, `PackageObservation`, `PartialClose`, `PartialCloseout`, `PerpetualHedge`, `PerpetualLedger`, `PerpetualPrices`, `PerpetualValuation`, `PortfolioCollateralRule`, `PortfolioExplain`, `PortfolioManagerRules`, `PortfolioMargin`, `PortfolioMarketRules`, `PositionActivity`, `PositionFill`, `PositionTransfer`, `PredictedPnl`, `Preset`, `QuantityKind`, `Reconciliation`, `ReconstructedMark`, `ResetPnl`, `RiskUniverse`, `Scale`, `Scales`, `Sensitivity`, `SettlementWindow`, `ShiftType`, `ShockRange`, `ShortOptionRules`, `SkewRules`, `SnapshotFigure`, `StandardMargin`, `StandardMarginAccount`, `StandardMarginRules`, `StandardMarket`, `StandardMarketRules`, `StatementLine`, `StressedAccountMargin`, `Subaccount`, `SubaccountReconciliation`, `SubaccountStatement`, `SwapCreditAdjustments`, `TradeAttribution`, `UnderlyingMarginRules`, `UnderlyingStress`, `VolShockRules`, `WindowValue`, `account_margin`, `accrue_funding`, `attribute_perpetual`, `catalogue`, `closeout_cost`, `compare_margins`, `compare_to_snapshot`, `credit`, `default_order`, `delta`, `equity`, `explain_intraday_pnl`, `explain_pnl`, `funding_premium`, `fx`, `impact_prices`, `inflation`, `liquidation_boundary`, `partial_closeout`, `periodic_funding`, `portfolio_margin`, `predicted_pnl`, `rates`, `reconcile`, `reconcile_marks`, `reconcile_subaccount`, `reconstruct_mark`, `replay_delta_hedge`, `reset_pnl`, `resolve_margin_manager`, `resolve_subaccount_manager`, `shock_margin_account`, `standard_margin`, `stress_margin_account`, `swap_credit_adjustments`, `value_perpetual`

### risk.AccountMargin

`account`, `as_of`, `available_funds`, `breached`, `detail`, `initial_margin`, `liquidation_boundary`, `maintenance_margin`, `manager`, `mark_to_market`, `method`, `partial_closeout`, `records`, `settlement`, `stress`, `subaccount`

### risk.Aggregation

`Bucketed`, `ByCurve`, `Ladder`, `Total`, `code`, `members`, `parse`

### risk.AssetClass

`Credit`, `Equity`, `Fx`, `Inflation`, `Rates`, `code`, `members`, `parse`

### risk.Axis

`Correlation`, `Credit`, `CreditVol`, `Equity`, `EquityVol`, `FuturePrice`, `Fx`, `FxVol`, `Inflation`, `InflationVol`, `Rate`, `RateVol`, `Recovery`, `Repo`, `SecuritySpread`, `code`, `members`, `parse`

### risk.Basis

`Par`, `Zero`, `code`, `members`, `parse`

### risk.BookLevel

`price`, `quantity`

### risk.CarryRollLeg

`Carry`, `Cash`, `Roll`, `Total`, `code`, `members`, `parse`

### risk.CarryRollReport

`amount`, `as_of`, `assumed`, `bp`, `currency`, `dv01`, `held`, `horizon`, `records`

### risk.CryptoOptionLedger

`cash`, `fill`, `quantity`, `records`, `settle`, `value`

### risk.DeltaHedgeReport

`attribution`, `hedge`, `interest`, `leg_records`, `rebalance_records`, `records`, `settlement`, `total`

### risk.Dimension

`AccountingTreatment`, `Business`, `Desk`, `Name`, `Portfolio`, `TradingLocation`, `code`, `members`, `parse`

### risk.EffectiveManager

`assigned`, `manager`, `method`, `portfolio`, `rules_effective`, `universe`

### risk.ExplainReport

`actual`, `after`, `before`, `cash`, `explained`, `order`, `records`

### risk.FundingAccrual

`closing_accrued`, `opening_accrued`, `paid`, `payments`, `records`, `settlement`

### risk.FundingPayment

`amount`, `time`

### risk.FundingPolicy

`hourly_rate`

### risk.HedgeAttribution

`delta`, `execution`, `financing`, `funding`, `gamma`, `residual`, `theta`, `total`, `volatility`

### risk.HedgePnl

`closed_at`, `ledger`, `pnl`, `underlying`

### risk.ImpactNotional

`amount`, `contracts`, `multiplier`, `quote`, `unit`

### risk.ImpactPrices

`impact_ask`, `impact_bid`, `notional`, `time`

### risk.IntradayPnl

`fill_records`, `option_records`, `records`, `residual`, `settlement`, `total`

### risk.LedgerEvent

`borrowing`, `cash`, `close`, `collateral`, `fee`, `funding`, `liquidation`, `settlement`, `trade`, `transfer`

### risk.LiquidationBoundary

`explanation`, `factor_records`, `maintenance_margin`, `reasons`, `records`, `surface_records`, `threshold`

### risk.ListedOptionGreeks

`delta`, `discount`, `forward`, `gamma`, `market`, `price`, `theta`, `vega`, `vol`

### risk.MarginComparison

`base_name`, `explanation`, `initial_change`, `item_records`, `maintenance_change`, `other_name`, `records`

### risk.MarginManager

`id`, `rules`

### risk.MarginScenario

`dampening`, `grid`, `spot_shock`, `vol_shock`

### risk.MarginStress

`mark_to_market`, `records`, `settlement`, `stressed_value`, `total`

### risk.MarginVolShock

`Down`, `Static`, `Up`, `code`, `members`, `parse`

### risk.MarkComparison

`difference`, `mark`, `reason`, `reference`, `time`

### risk.MarkObservation

`perp`, `spot`, `time`

### risk.MarkProfile

`lower_ratio`, `max_gap`, `perp_price`, `upper_ratio`, `window`

### risk.Measure

`Npv`, `aggregation`, `axis`, `basis`, `code`, `members`, `parse`, `scale`

### risk.OrderBook

`asks`, `bids`, `time`

### risk.PartialCloseout

`cost`, `explanation`, `margin_after`, `margin_before`, `outcome`, `records`, `requirement_released`, `residual`, `value_after`, `value_before`

### risk.PerpetualLedger

`average_entry`, `borrowing`, `cash`, `cash_moved`, `collateral_moved`, `cumulative_funding`, `equity`, `fees`, `funding_history`, `funding_settled`, `pending_funding`, `project_funding`, `quantity`, `realised`, `records`, `replay`, `settlement_price`, `time`, `trading_settled`, `unrealised`, `unsettled`, `unsettled_transferred`

### risk.PerpetualValuation

`equity`, `fair_basis`, `funding_sensitivity`, `mark_basis`, `notional`, `premium`, `quantity`, `records`, `settlement_amount`, `unrealised`, `unsettled`

### risk.PortfolioExplain

`records`, `total`

### risk.PortfolioMargin

`bucket_records`, `initial_margin`, `maintenance_margin`, `mark_to_market`, `position_records`, `records`, `scenario_records`, `settlement`

### risk.PredictedPnl

`actual`, `after`, `before`, `by_axis`, `cross_gamma`, `first_order`, `gamma_closure`, `own_gamma`, `quadratic`, `records`, `resets`, `residual`

### risk.Preset

`asset_class`, `default_scale`, `how`, `measure`, `name`, `per`, `requires`

### risk.QuantityKind

`Correlation`, `Fx`, `Price`, `Rate`, `Recovery`, `Spread`, `Vol`, `code`, `members`, `parse`

### risk.Reconciliation

`records`, `total_difference`, `total_residual`

### risk.ReconstructedMark

`clamp`, `mark`, `premium`, `spot`, `time`, `unclamped`

### risk.ResetPnl

`after`, `before`, `records`, `total`

### risk.RiskUniverse

`name`, `settlement`

### risk.Scale

`Bp`, `Percent`, `Unit`, `VolPoint`, `code`, `custom`, `factor`, `members`, `parse`

### risk.Scales

`get`

### risk.Sensitivity

`Correlation`, `Recovery`, `RecoveryQuoteHeld`, `code`, `members`, `parse`

### risk.SettlementWindow

`value`

### risk.ShiftType

`Absolute`, `Relative`, `code`, `members`, `parse`

### risk.StandardMargin

`available_funds`, `capacity_records`, `gross_notional`, `initial_margin`, `leverage`, `maintenance_margin`, `mark_to_market`, `open_orders_margin`, `order_records`, `records`, `settlement`, `universe`

### risk.StatementLine

`difference`, `instrument`, `item`, `statement`, `trades`

### risk.StressedAccountMargin

`initial_after`, `initial_before`, `maintenance_after`, `maintenance_before`, `records`

### risk.SubaccountReconciliation

`differences`, `records`, `settlement`, `subaccount`, `trade_records`, `trades`

### risk.SwapCreditAdjustments

`adjusted_npv`, `as_of`, `clean_npv`, `counterparty`, `counterparty_recovery`, `currency`, `cva`, `default_convention`, `discount_curve`, `dva`, `fixed_rate`, `limitations`, `own_recovery`, `records`, `reporting_party`

### risk.TradeAttribution

`borrowing`, `cash_moved`, `closing_cash`, `collateral_moved`, `end`, `fees`, `funding`, `funding_settled`, `funding_unsettled`, `instrument`, `opening_cash`, `pending_funding`, `quantity`, `settlement`, `start`, `total`, `trade`, `trading`, `trading_settled`, `trading_unsettled`

### risk.WindowValue

`delta`, `difference`, `elapsed_weight`, `fair_value`, `gamma`, `index`, `official`, `remaining_weight`, `running_average`, `theta`, `vega`, `venue_mark`, `venue_reference`

## templates

`SwapLeg`, `TemplateFamily`, `XccyLegSide`, `catalogue`, `cross_currency`, `get`, `swap`, `swap_conventions`

### templates.SwapLeg

`Fixed`, `Float`, `code`, `members`, `parse`

### templates.TemplateFamily

`Bond`, `CatastropheBond`, `Cds`, `ConvertibleBond`, `CreditIndex`, `Deposit`, `FloatFloatSwaption`, `Fra`, `Future`, `FutureOption`, `FxSwap`, `FxVol`, `MeetingOis`, `Ndf`, `Ndo`, `Nds`, `Ois`, `Repo`, `Swaption`, `TenorBasis`, `Trs`, `Vanilla`, `Xccy`, `Zcs`, `code`, `label`, `members`, `parse`

### templates.XccyLegSide

`Leg1`, `Leg2`, `code`, `members`, `parse`

## vols

`AtmConvention`, `ButterflyForm`, `CpiVolSurface`, `CreditVolSurface`, `DeltaConvention`, `FutureOptionVolSurface`, `FxVolSmile`, `FxVolSurface`, `ListedVolFit`, `ListedVolSlice`, `ListedVolSurface`, `OptionChain`, `OptionQuoteConvention`, `RateVolSurface`, `SabrFit`, `SabrFormula`, `SabrParameter`, `SabrRegistry`, `SabrSpec`, `SabrVolSurface`, `SmileDynamics`, `StrikeAxis`, `StripScheme`, `SviParameters`, `VolConvention`, `YoyVolSurface`, `alpha_from_atm`, `atm_delta_neutral_strike`, `calibrate_listed_vols`, `calibrate_sabr`, `calibrate_sabr_with_atm`, `caplet_forwards`, `caplet_smile`, `caplet_vols`, `fx_delta`, `sabr_implied_vol`, `strike_from_delta`, `swaption_forwards`

### vols.AtmConvention

`DeltaNeutral`, `code`, `members`, `parse`

### vols.ButterflyForm

`Broker`, `Smile`, `code`, `members`, `parse`

### vols.CpiVolSurface

`expiries`, `flat`, `strikes`, `vol`, `vol_convention`

### vols.CreditVolSurface

`flat`, `points`, `vol`

### vols.DeltaConvention

`Fwd`, `PaFwd`, `PaSpot`, `Spot`, `code`, `members`, `parse`

### vols.FutureOptionVolSurface

`day_count`, `expiries`, `flat`, `reference`, `strikes`, `vol`, `vol_convention`

### vols.FxVolSmile

`from_quotes`, `quotes`, `vols`

### vols.FxVolSurface

`day_count`, `expiries`, `quotes`, `smile`, `strike_at_delta`, `vol_at_quote`, `vol_at_strike`

### vols.ListedVolFit

`arbitrage_records`, `parameters`, `rejected_records`, `residual_records`, `ssvi`, `ssvi_parameters`, `svi`

### vols.ListedVolSlice

`discount`, `expiry`, `forward`, `quote_convention`, `svi`, `time`

### vols.ListedVolSurface

`arbitrage_records`, `butterfly`, `delta_convention`, `discount`, `forward`, `greeks`, `option_market`, `quote`, `risk_reversal`, `slices`, `strike_at`, `term_structure`, `time`, `underlying`, `vol`, `vol_at`, `with_spot_shock`

### vols.OptionQuoteConvention

`Premium`, `Vol`, `code`, `members`, `parse`

### vols.RateVolSurface

`cube`, `day_count`, `expiries`, `linear_volatility`, `smile`, `strike_axis`, `strikes`, `tenors`, `vol`, `vol_convention`, `with_linear_volatility`

### vols.SabrFit

`diagnostics`, `surface`

### vols.SabrFormula

`HaganLognormal`, `HaganNormal`, `NormalBetaZero`, `code`, `members`, `parse`

### vols.SabrParameter

`AtmVol`, `Nu`, `Rho`, `code`, `members`, `parse`

### vols.SabrRegistry

`Cap`, `Swaption`, `code`, `members`, `parse`

### vols.SabrSpec

`accept`, `beta`, `formula`, `interpolate_alpha`, `max_restarts`, `shift`, `vega_weighted`

### vols.SabrVolSurface

`beta`, `expiries`, `formula`, `interpolates_alpha`, `is_fitted`, `node_parameters`, `shift`, `tenors`, `vol`, `vol_convention`, `with_alpha_interpolation`

### vols.SmileDynamics

`StickyDelta`, `StickyStrike`, `code`, `members`, `parse`

### vols.StrikeAxis

`Absolute`, `SpreadToAtm`, `code`, `members`, `parse`

### vols.StripScheme

`ConstantBetweenQuotes`, `PerCaplet`, `code`, `members`, `parse`

### vols.SviParameters

`a`, `b`, `butterfly`, `least_variance`, `m`, `rho`, `sigma`, `total_variance`

### vols.VolConvention

`Lognormal`, `Normal`, `code`, `members`, `parse`

### vols.YoyVolSurface

`displacement`, `expiries`, `flat`, `strikes`, `vol`, `vol_convention`

## calibration.helpers

`deposit`, `fra`, `future`, `fx_swap`, `meeting`, `swap`, `tenor_basis`, `turn`, `xccy_basis`

## risk.credit

`CORRELATION`, `CORRELATION_BUMPED`, `CREDIT_VEGA`, `CREDIT_VEGA_LADDER`, `CS01`, `CS01_BUCKETED`, `CS01_BY_CURVE`, `PAR_CS01_LADDER`, `RECOVERY01`, `RECOVERY_BUMPED`, `RECOVERY_QUOTE_HELD`, `SPREAD01`

## risk.equity

`EQUITY_DELTA`, `EQUITY_VEGA`

## risk.fx

`FX_DELTA`, `FX_VEGA`, `FX_VEGA_LADDER`

## risk.inflation

`INF01`, `INF01_BUCKETED`, `INF01_LADDER`, `INFLATION_VEGA`, `INFLATION_VEGA_LADDER`

## risk.rates

`DV01`, `DV01_BUCKETED`, `DV01_BY_CURVE`, `DV01_LADDER`, `FUTURE_DELTA`, `MARKET_VEGA`, `PAR_DV01`, `PAR_LADDER`, `REPO01`, `VEGA`, `VEGA_LADDER`, `VEGA_PAR`, `VEGA_PAR_LADDER`
