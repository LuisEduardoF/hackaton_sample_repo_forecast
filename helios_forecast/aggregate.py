"""Order lines -> monthly demand series per (sku, customer_segment).

This is the step that takes the data from "one row per order line" to the grain
the model works at. Two decisions worth knowing about are made here:

  * Cancelled orders are excluded. They are not demand that was met or missed;
    they are demand that evaporated.
  * A line is attributed to the month of `order_date`, not `ship_date`. The
    forecast drives a production-rate decision (business/01), and the plant
    needs to know when demand was nominated, not when a truck left.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date

from .dates import add_months, months_between
from .models import OrderLine

SegmentKey = tuple[str, str]  # (sku, customer_segment)


@dataclass
class DemandHistory:
    """Monthly demand totals, keyed by (sku, customer_segment)."""

    series: dict[SegmentKey, dict[date, float]]
    line_counts: Counter
    first_month: dict[SegmentKey, date]
    last_month: date | None
    customer_totals: dict[SegmentKey, Counter]

    def top_customer_for(self, key: SegmentKey) -> tuple[str, float] | None:
        """The single largest customer behind `key`, by lifetime tonnes.

        Sales Ops asked for this in the monthly review: when a segment forecast
        moves, the first question is always "which account is driving it?", and
        today that means going back to the OMS export by hand.
        """
        totals = self.customer_totals.get(key)
        if not totals:
            return None
        customer_id, tonnes = totals.most_common(1)[0]
        return customer_id, round(tonnes, 1)

    def months_for(self, key: SegmentKey, until: date) -> list[date]:
        """Contiguous months for `key`, from its first activity up to `until`.

        Months with no orders are included as zeros rather than skipped: for
        spot demand a quiet month is information, and dropping it would bias
        the level upwards.
        """
        start = self.first_month.get(key)
        if start is None or start >= until:
            return []
        return [
            add_months(start, i) for i in range(months_between(start, until))
        ]

    def values_for(self, key: SegmentKey, months: list[date]) -> list[float]:
        month_map = self.series.get(key, {})
        return [month_map.get(month, 0.0) for month in months]


def build_history(lines: list[OrderLine]) -> DemandHistory:
    series: dict[SegmentKey, dict[date, float]] = defaultdict(
        lambda: defaultdict(float)
    )
    line_counts: Counter = Counter()
    first_month: dict[SegmentKey, date] = {}
    last_month: date | None = None
    customer_totals: dict[SegmentKey, Counter] = defaultdict(Counter)

    for line in lines:
        if line.order_status == "cancelled":
            continue

        key = (line.sku, line.customer_segment)
        month = line.order_month

        series[key][month] += line.quantity_tonnes
        line_counts[key] += 1
        customer_totals[key][line.customer_id] += line.quantity_tonnes

        if key not in first_month or month < first_month[key]:
            first_month[key] = month
        if last_month is None or month > last_month:
            last_month = month

    return DemandHistory(
        series={key: dict(months) for key, months in series.items()},
        line_counts=line_counts,
        first_month=first_month,
        last_month=last_month,
        customer_totals=dict(customer_totals),
    )
