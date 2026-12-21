"""Synthetic market history, cash-flow reconciliation and full repricing."""

import datetime as dt
import math
from importlib.metadata import version

import helixio as h

from . import core as c


def _history(t):
    from helixio_connect import BloombergDummySource

    day = dt.date.fromisoformat(t.date)
    dates = []
    while len(dates) < t.days:
        if day.weekday() < 5:
            dates.append(day)
        day -= dt.timedelta(days=1)
    snapshots = []
    for day in dates:
        try:
            market = (
                h.MarketContext(day)
                .with_data_source(BloombergDummySource(seed=42))
                .fetch([("discount", "USD")])
            )
            nodes = market.curve("discount(USD)").nodes().to_dict()
        except (h.HelixError, KeyError, ValueError) as exc:
            raise c.ToolError(f"Missing Connect USD discount data for {day}") from exc
        if not nodes["date"] or any(v is None or v <= 0 for v in nodes["discount_factor"]):
            raise c.ToolError(f"Incomplete Connect USD curve for {day}")
        snapshots.append(
            {
                "date": day.isoformat(),
                "nodes": [
                    {"date": d.isoformat(), "discount_factor": v, "zero_rate_decimal": r}
                    for d, v, r in zip(
                        nodes["date"], nodes["discount_factor"], nodes["zero_rate"], strict=True
                    )
                ],
            }
        )
    return {
        "status": "built",
        "as_of": t.date,
        "source": "BloombergDummySource",
        "seed": 42,
        "connect_version": version("helixio-connect"),
        "snapshots": snapshots,
    }


def _flows(p, market):
    if isinstance(p, c.Forward):
        date = dt.date.fromisoformat(p.value_date)
        amount = p.amount_eur if p.side == "buy" else -p.amount_eur
        for cur, qty, fx in [
            ("EUR", amount, market.fx_rate_today("EUR", "USD")),
            ("USD", -amount * p.usd_per_eur, 1.0),
        ]:
            df = market.discount_factor(cur, date)
            yield {
                "currency": cur,
                "payment_date": p.value_date,
                "signed_amount": qty,
                "discount_factor": df,
                "fx_today_usd": fx,
                "pv_usd": qty * df * fx,
            }
    else:
        rows = c._instrument(p).cashflow_records(market).to_dict()
        for i, pv in enumerate(rows["pv"]):
            yield {
                "currency": rows["currency"][i],
                "payment_date": rows["payment_date"][i].isoformat(),
                "signed_amount": math.copysign(abs(rows["amount"][i]), pv),
                "discount_factor": rows["discount_factor"][i],
                "fx_today_usd": 1.0,
                "pv_usd": pv,
            }


def _vol(points):
    expiry, delivery = dt.date(2027, 3, 23), dt.date(2027, 3, 25)
    market, inputs = c._sofr()
    market = c._fx_market(market)
    call = h.products.fx_option(
        "EUR", "USD", base_amount=1e6, kind="call", expiry=expiry, value_date=delivery, strike=1.11
    )

    def price(vol):
        surface = h.vols.FxVolSurface("EUR", "USD", c.AS_OF, [(expiry, vol, 0.0, 0.0)])
        return call.npv(market.with_fx_vols(surface))

    base = price(0.10)
    shocked = price(0.10 + points / 100)
    return {
        "status": "priced",
        "market": inputs | c.FX_INPUTS | {"vol_decimal": 0.10},
        "contract": {
            "kind": "call",
            "strike": 1.11,
            "amount_eur": 1e6,
            "expiry": expiry.isoformat(),
            "delivery": delivery.isoformat(),
        },
        "npv_usd": base,
        "shocked_npv_usd": shocked,
        "change_usd": shocked - base,
    }


def analyze(t):
    if isinstance(t, c.Snapshot):
        return _history(t)
    if isinstance(t, c.VolShock):
        return _vol(t.points)
    base = c._portfolio(t)
    if isinstance(t, c.Explain):
        market = c._fx_market(c._sofr()[0])
        for p, line in zip(t.positions, base["positions"], strict=True):
            flows = list(_flows(p, market))
            residual = math.fsum(f["pv_usd"] for f in flows) - line["npv_usd"]
            if not math.isclose(residual, 0, abs_tol=max(1e-6, abs(line["npv_usd"]) * 1e-10)):
                raise c.ToolError("Cash flows do not reconcile")
            line.update(cashflows=flows, residual_usd=residual)
        return base
    quotes = base["market"]["sofr_par_decimal"].copy()
    spot = c.FX_INPUTS["spot_usd_per_eur"]
    if t.shock == "fx":
        spot *= 1 + t.size / 100
    else:
        for i, key in enumerate(quotes):
            weight = 1 if t.shock == "parallel" else 2 * i / (len(quotes) - 1) - 1
            quotes[key] += weight * t.size / 10000
    market = h.MarketContext(c.AS_OF).with_recipe_quotes("USD", {"USD-SOFR-OIS": quotes})
    market = c._fx_market(market).with_fx_rates([("EUR", "USD", spot)])
    book = h.Book(
        [(str(i), c._instrument(p), 1.0) for i, p in enumerate(t.positions)], market=market
    )
    shocked = book.report([h.risk.NPV]).one("value")
    return base | {
        "shocked_market": {
            "sofr_par_decimal": quotes,
            "spot_usd_per_eur": spot,
            "eur_flat_decimal": c.FX_INPUTS["eur_flat_decimal"],
        },
        "shocked_npv_usd": shocked,
        "change_usd": shocked - base["npv_usd"],
    }
