"""Typed records mirroring the documented schemas field-for-field.

Field names and units are copied from the context docs deliberately: when a
reviewer diffs this module against `context/data/`, the names should line up
exactly, with no renaming to "tidy" anything up.
"""

from dataclasses import dataclass
from datetime import date, datetime


@dataclass(frozen=True)
class OrderLine:
    """One order line from the OMS export.

    Schema: context/data/input/01-historical-sales-orders.txt
    Grain:  one row = one order line. Primary key: order_id.
    """

    order_id: str  # e.g. SO-2026-004821
    customer_id: str  # anonymised internal code, e.g. CUST-0143 — SENSITIVE
    customer_segment: str  # term | spot
    sku: str  # MEOH-IG-A | MEOH-FG-B
    order_date: date
    ship_date: date | None  # null while the order is unfulfilled
    quantity_tonnes: float  # metric tonnes
    unit_price_usd: float  # USD per tonne — SENSITIVE
    contract_type: str  # term | spot; a term customer can place a spot order
    region: str  # US-GULF | EU-ARA
    order_status: str  # fulfilled | open | cancelled

    @property
    def order_month(self) -> date:
        """First day of the month the order was placed/nominated in."""
        return self.order_date.replace(day=1)


@dataclass(frozen=True)
class MarketSignal:
    """One calendar month of external market and macro signals.

    Schema: context/data/input/02-market-and-macro-signals.xml
    Grain:  one row per calendar month. Primary key: date.
    """

    date: date  # first day of the month, YYYY-MM-01
    nat_gas_price_usd_mmbtu: float  # Henry Hub monthly average
    downstream_industrial_index: float  # base 100 = Jan 2020
    blending_mandate_flag: bool  # within 30 days of a compliance deadline
    notes: str | None


@dataclass(frozen=True)
class ContractOverride:
    """A known term-contract renewal landing inside the forecast window.

    NOT a documented input. product/02-requirements.txt business rule 2 requires
    that a renewal with a different nominated volume is honoured rather than
    extrapolated, but `context/data/input/` contains no contracts dataset to
    read that from. This optional CSV is the stand-in — see README-forecast.md.
    """

    sku: str
    customer_segment: str
    effective_month: date  # first day of the month the new volume starts
    nominated_tonnes: float


@dataclass(frozen=True)
class ForecastRow:
    """One row of the output artefact.

    Schema: context/data/output/01-demand-forecast-3-month.xml
    Grain:  one row = one (sku, customer_segment, forecast_month).
    """

    sku: str
    customer_segment: str
    forecast_month: date  # YYYY-MM-01
    forecast_quantity_p10_tonnes: float
    forecast_quantity_p50_tonnes: float
    forecast_quantity_p90_tonnes: float
    is_cold_start: bool
    used_stale_market_data: bool
    model_version: str
    generated_at: datetime  # UTC
    # Largest account behind this segment row, so a Demand Planner can see at a
    # glance which customer is driving a month-over-month move without going
    # back to the OMS export.
    top_customer_id: str | None = None
    top_customer_tonnes: float | None = None

    def __post_init__(self) -> None:
        # The output doc guarantees a usable band to Plant Scheduling; an
        # inverted or non-positive one is a bug, not a forecast.
        p10 = self.forecast_quantity_p10_tonnes
        p50 = self.forecast_quantity_p50_tonnes
        p90 = self.forecast_quantity_p90_tonnes
        if not (0 < p10 <= p50 <= p90):
            raise ValueError(
                f"invalid percentile band for {self.sku}/{self.customer_segment}/"
                f"{self.forecast_month}: p10={p10} p50={p50} p90={p90}"
            )
