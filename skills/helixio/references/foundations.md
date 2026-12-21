# From dates to payments

Start with the valuation date, trade date, effective date and termination.
Keep accrual periods distinct from payment dates. Read a template's calendar,
day count, frequency, end-of-month rule and lags before overriding a convention.
For an odd first or last coupon inspect the stub period explicitly.

This synthetic EUR example uses a receiver leg, annual coupons and a two-day
payment lag. The fixed rate is a decimal, the notional is in EUR and payment
dates are business days. A coupon amount is undiscounted.

```python
import datetime as dt
import helixio as hlx

start, end = dt.date(2026, 11, 4), dt.date(2028, 11, 6)
calendar = hlx.Calendar("EUTA")
schedule = hlx.dates.schedule(start, end, hlx.dates.Frequency.Annual, calendar)
payments = schedule.payment_dates(2, calendar)
leg = hlx.legs.fixed_rate_leg(
    schedule, payments, "EUR", notional=1000000, fixed_rate=0.03, day_count=hlx.dates.DayCountFraction.ThirtyE360,
    direction=hlx.legs.Direction.Receive, discount="EUR",
)
assert len(leg.coupons()) == len(schedule.periods()) > 0
for coupon in leg.coupons():
    assert calendar.is_business_day(coupon.payment_date())
    assert coupon.amount() > 0
    print(coupon.payment_date(), coupon.amount())
```

For a floating leg, identify the index, reset dates and historical fixings
before projecting future coupons. Inspect `foundations/indices_and_fixings`
and `cashflows/legs_and_coupons` in the example index. Keep each signed leg
separate until currency conversion and discounting have been specified.

## Counting days and recovering dates

Use `hlx.dates.DayCountFraction.members()` to list the 22 named conventions.
Call `day_count` for the integer numerator and `year_fraction` for accrual.
Reversed ISDA and AFB intervals now negate the forward result. BUS/252
includes the original start in either direction. Use `day_count_with_calendar`
for a specific holiday calendar. The default uses BRBD.

The inclusive actual rules add one to signed days, including on reversed
spans. The original `1/1` returns zero on equal dates and `1/1.INCLUSIVE`
returns one. Keep these choices off curve time axes. NASD parses as `30/360`.
Use `30U/360` with scheduled `end_of_month=True` for the US February rule.
Italian 30/360 maps February days above 27 to 30. Simple uses bond-basis
counts but annualizes matching days or a shorter month end as whole months.

For ACT/365.CANADIAN use `DayCountFraction.canadian_year_fraction` with
both regular reference dates. Pass adjacent accrual dates and one pair of
reference dates per coupon to `canadian_accruals` for irregular schedules.
Each amount is the coupon's fraction times its notional and annual rate.

Use `year_fraction_to_date` with the original calendar or period inputs.
Several dates can have the same fraction. An exact corrected estimate wins,
and equal-distance neighbors favor the direction of search. Unit counters
have no date inverse.
