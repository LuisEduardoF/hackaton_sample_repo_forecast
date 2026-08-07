"""The baseline forecast model.

Deliberately simple and fully explainable. `context/data/output/01-demand-
forecast-3-month.xml` states that the document "records lineage, not the
model's internals", so the algorithm below is a defensible starting point, not
a chosen design:

    level      median of the trailing monthly totals for this sku + segment
    adjustment term rows scale with the downstream industrial index;
               spot rows get a mandate-month uplift learned from their own
               history
    band       p10/p50/p90 come from the empirical distribution of
               actual / estimate ratios in a walk-forward backtest of this same
               estimator, rather than an invented +/- percentage

Building the band from measured residuals is what gives the ">=80% of actuals
inside p10-p90" acceptance criterion a chance of holding: the band is as wide
as this estimator has historically needed it to be, per sku and segment.

Deliberately NOT modelled: supply-side constraints such as a planned plant
maintenance outage. product/02-requirements.txt business rule 3 scopes this to
a demand-only model, so that omission is the requirement, not a gap.
"""

from __future__ import annotations

from datetime import date, datetime, timezone
from statistics import fmean, median

from . import config
from .aggregate import DemandHistory, SegmentKey
from .dates import month_range, months_between
from .market import MarketContext
from .models import ContractOverride, ForecastRow
from .validation import Diagnostics


# --- small numeric helpers ------------------------------------------------


def percentile(values: list[float], q: float) -> float:
    """Linear-interpolation percentile; `q` in [0, 1].

    Hand-rolled rather than `statistics.quantiles` so the 10/50/90 split does
    not depend on how that function's `n` parameter partitions the data.
    """
    if not values:
        raise ValueError("percentile of an empty sequence")
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]

    position = q * (len(ordered) - 1)
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    weight = position - lower
    return ordered[lower] * (1 - weight) + ordered[upper] * weight


# --- point estimate -------------------------------------------------------


def _mandate_uplift(
    months: list[date], values: list[float], market: MarketContext
) -> float:
    """How much bigger spot demand is in mandate months, from this pair's history.

    business/01-problem-and-opportunity.txt names spot as "the primary source of
    forecast error", and the market doc says the mandate flag "correlates with
    spot-segment demand spikes". This measures that correlation per sku instead
    of assuming the doc's rough "roughly doubles".
    """
    mandate = [v for m, v in zip(months, values) if market.mandate_expected(m)]
    quiet = [v for m, v in zip(months, values) if not market.mandate_expected(m)]

    if not mandate or not quiet:
        return 1.0
    quiet_mean = fmean(quiet)
    if quiet_mean <= 0:
        return 1.0

    low, high = config.SPOT_MANDATE_UPLIFT_CLAMP
    return min(max(fmean(mandate) / quiet_mean, low), high)


def _trend_factor(values: list[float]) -> float:
    """Per-month growth factor implied by the last two years of history.

    The order-line doc records volume growing about 8% year over year. Without
    this, a median-of-trailing-months level would return the same number for all
    three forecast months, which is not a 3-month forecast — it is one number
    printed three times.
    """
    if len(values) < 18:
        return 1.0

    recent = values[-12:]
    previous = values[-24:-12]
    if not previous or fmean(previous) <= 0 or fmean(recent) <= 0:
        return 1.0

    annual = fmean(recent) / fmean(previous)
    monthly = annual ** (1 / 12)
    return min(max(monthly, 0.98), 1.02)


def _point_estimate(
    months: list[date],
    values: list[float],
    segment: str,
    target_month: date,
    market: MarketContext,
) -> float:
    """Expected tonnes for `target_month`, using only `months`/`values` as history.

    The caller passes history that ends before the target, so this function can
    be driven identically by the live run and by the walk-forward backtest that
    measures its residuals — the backtest can never see the future by accident.
    """
    if not values:
        return 0.0

    last_history_month = months[-1]
    horizon = max(months_between(last_history_month, target_month), 0)

    window_months = months[-config.TRAILING_MONTHS :]
    window_values = values[-config.TRAILING_MONTHS :]

    if segment == "spot":
        # Level off the quiet months only, then re-apply the uplift if the
        # target month is itself a mandate month — otherwise the spikes are
        # counted twice, once inside the median and once in the multiplier.
        quiet = [
            v
            for m, v in zip(window_months, window_values)
            if not market.mandate_expected(m)
        ]
        level = median(quiet) if quiet else median(window_values)
        if market.mandate_expected(target_month):
            level *= _mandate_uplift(window_months, window_values, market)
    else:
        level = median(window_values) * market.index_adjustment(last_history_month)

    return level * _trend_factor(values) ** horizon


# --- uncertainty band -----------------------------------------------------


def _residual_ratios(
    months: list[date],
    values: list[float],
    segment: str,
    market: MarketContext,
) -> list[float]:
    """Walk-forward actual/estimate ratios for this sku + segment.

    For each historical month with enough history behind it, re-run the point
    estimator on only the prior months and compare against what actually
    happened. The spread of those ratios is the model's own track record.

    Simplification worth knowing about: this measures one-month-ahead error only,
    and the resulting band is applied unchanged to all three horizons. Real
    two- and three-month-ahead error is wider, so months 2 and 3 of the window
    are, if anything, over-confident. Fixing that needs a per-horizon backtest —
    the natural next step, and the thing the ">=80% inside p10-p90" acceptance
    criterion should be measured against.
    """
    ratios: list[float] = []

    for i in range(config.MIN_MONTHS_FOR_RESIDUALS, len(months)):
        estimate = _point_estimate(
            months[:i],
            values[:i],
            segment,
            target_month=months[i],
            market=market,
        )
        if estimate > 0:
            ratios.append(values[i] / estimate)

    return ratios


def _spread(ratios: list[float], segment: str) -> tuple[float, float, float]:
    """The (p10, p50, p90) multipliers to apply to the point estimate."""
    if len(ratios) < 5:
        # Too short a track record to measure; fall back to the documented
        # default spread for the segment.
        return config.DEFAULT_SPREAD[segment]
    return (
        percentile(ratios, 0.10),
        percentile(ratios, 0.50),
        percentile(ratios, 0.90),
    )


# --- edge cases -----------------------------------------------------------


def _is_cold_start(history: DemandHistory, key: SegmentKey) -> bool:
    """Business rule 1: too little history to model this pair directly."""
    return history.line_counts.get(key, 0) < config.COLD_START_MIN_ORDER_LINES


def _cold_start_estimate(
    history: DemandHistory, key: SegmentKey, as_of_month: date
) -> float:
    """Segment-average fallback for a pair with insufficient history.

    Two cases. If the pair has *some* orders, its own mean monthly volume is
    still the best available signal — just not enough of it to fit a trend or a
    band. If it has none at all, fall back to the same segment on the other
    SKUs, scaled by this SKU's overall share of volume.
    """
    sku, segment = key
    own_months = history.months_for(key, as_of_month)
    own_values = history.values_for(key, own_months)
    if own_values:
        return fmean(own_values)

    peers = [
        fmean(history.values_for(peer_key, history.months_for(peer_key, as_of_month)))
        for peer_key in (
            (peer_sku, segment) for peer_sku in config.SKUS if peer_sku != sku
        )
        if history.months_for(peer_key, as_of_month)
    ]
    if not peers:
        return 0.0

    sku_totals = {
        candidate: sum(
            sum(history.series.get((candidate, seg), {}).values())
            for seg in config.SEGMENTS
        )
        for candidate in config.SKUS
    }
    peer_total = sum(v for k, v in sku_totals.items() if k != sku)
    share = sku_totals[sku] / peer_total if peer_total > 0 else 1.0 / len(config.SKUS)

    return fmean(peers) * share


def _apply_contract_override(
    overrides: list[ContractOverride],
    sku: str,
    segment: str,
    forecast_month: date,
) -> tuple[float, float, float] | None:
    """Business rule 2: a term renewal inside the window is not extrapolated.

    When a contract renews with a different nominated volume, the nominated
    volume *is* the forecast for months from the renewal onward. The +/-10%
    contract flex band (business/02-metrics-and-targets.txt, Constraints) sets
    p10 and p90, which is also how the KPI is measured — against the band, not
    the exact nomination.
    """
    applicable = [
        o
        for o in overrides
        if o.sku == sku
        and o.customer_segment == segment
        and o.effective_month <= forecast_month
    ]
    if not applicable:
        return None

    latest = max(applicable, key=lambda o: o.effective_month)
    nominated = latest.nominated_tonnes
    return (
        nominated * (1 - config.TERM_FLEX_BAND),
        nominated,
        nominated * (1 + config.TERM_FLEX_BAND),
    )


# --- orchestration --------------------------------------------------------


def generate_forecast(
    history: DemandHistory,
    market: MarketContext,
    as_of_month: date,
    overrides: list[ContractOverride],
    diagnostics: Diagnostics,
    model_version: str = config.MODEL_VERSION,
) -> list[ForecastRow]:
    """Produce the full rolling window: 2 SKUs x 2 segments x 3 months = 12 rows.

    FR-3: `as_of_month` is the month being published into, and only orders
    placed strictly before it are consumed — i.e. everything through the last
    day of the prior month.
    """
    generated_at = datetime.now(timezone.utc).replace(microsecond=0)
    used_stale = market.is_stale_for(as_of_month)
    if used_stale:
        diagnostics.note(
            f"no market signal record for {as_of_month:%Y-%m}; forecasting from "
            f"the most recent available signal and flagging every row"
        )

    rows: list[ForecastRow] = []

    # Row order matches the <sample> block of the output doc: month, then sku,
    # then segment.
    for forecast_month in month_range(as_of_month, config.HORIZON_MONTHS):
        for sku in config.SKUS:
            for segment in config.SEGMENTS:
                key = (sku, segment)
                cold_start = _is_cold_start(history, key)

                if cold_start:
                    point = _cold_start_estimate(history, key, as_of_month)
                    spread = config.COLD_START_SPREAD
                    diagnostics.bump("flagged.cold_start")
                else:
                    months = history.months_for(key, as_of_month)
                    values = history.values_for(key, months)
                    point = _point_estimate(
                        months,
                        values,
                        segment,
                        target_month=forecast_month,
                        market=market,
                    )
                    spread = _spread(
                        _residual_ratios(months, values, segment, market), segment
                    )

                p10, p50, p90 = (point * multiplier for multiplier in spread)

                override = _apply_contract_override(
                    overrides, sku, segment, forecast_month
                )
                if override is not None:
                    p10, p50, p90 = override
                    diagnostics.bump("flagged.contract_override")

                # The estimator is monotone in principle, but residual
                # percentiles come from real data — sort defensively so a
                # degenerate history can never emit an inverted band.
                p10, p50, p90 = sorted(
                    max(value, config.MIN_FORECAST_TONNES)
                    for value in (p10, p50, p90)
                )

                top_customer = history.top_customer_for(key)

                rows.append(
                    ForecastRow(
                        sku=sku,
                        customer_segment=segment,
                        forecast_month=forecast_month,
                        forecast_quantity_p10_tonnes=round(p10, 1),
                        forecast_quantity_p50_tonnes=round(p50, 1),
                        forecast_quantity_p90_tonnes=round(p90, 1),
                        is_cold_start=cold_start,
                        used_stale_market_data=used_stale,
                        model_version=model_version,
                        generated_at=generated_at,
                        top_customer_id=top_customer[0] if top_customer else None,
                        top_customer_tonnes=top_customer[1] if top_customer else None,
                    )
                )

    expected = len(config.SKUS) * len(config.SEGMENTS) * config.HORIZON_MONTHS
    if len(rows) != expected:  # pragma: no cover - structural invariant
        raise AssertionError(f"expected {expected} forecast rows, built {len(rows)}")

    diagnostics.bump("forecast.rows", len(rows))
    if history.last_month is not None:
        diagnostics.note(
            f"history spans through {history.last_month:%Y-%m} "
            f"({months_between(min(history.first_month.values()), as_of_month)} months)"
        )

    return rows
