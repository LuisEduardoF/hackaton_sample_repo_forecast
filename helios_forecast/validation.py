"""Arrival validation and the documented data-quality repairs.

Two distinct jobs, kept separate on purpose:

  * `validate_*`  — the "Validation rules" sections of the input docs. These
    say what must be true for a row to be accepted at all.
  * `repair_*`    — the "Quality" sections. These are known, named historical
    defects in the Helios feeds. Each repair function names its incident so
    nobody later mistakes it for a generic cleanup step and deletes it.

Nothing here raises on a bad row. A monthly refresh has to ship (NFR-1), so
rejects are counted and surfaced in the run summary instead.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field

from . import config
from .dates import is_month_start
from .models import MarketSignal, OrderLine


@dataclass
class Diagnostics:
    """What the run wants to tell a human afterwards."""

    counts: Counter = field(default_factory=Counter)
    messages: list[str] = field(default_factory=list)

    def bump(self, key: str, n: int = 1) -> None:
        if n:
            self.counts[key] += n

    def note(self, message: str) -> None:
        self.messages.append(message)


# --- validation -----------------------------------------------------------


def validate_order_lines(
    lines: list[OrderLine], diagnostics: Diagnostics
) -> list[OrderLine]:
    """Apply the Validation rules from 01-historical-sales-orders.txt.

    quantity_tonnes > 0; order_status in the three documented values;
    ship_date >= order_date when present; order_id and customer_id non-null.
    """
    kept: list[OrderLine] = []

    for line in lines:
        if not line.order_id or not line.customer_id:
            diagnostics.bump("rejected.missing_key")
            continue
        if line.quantity_tonnes is None or line.quantity_tonnes <= 0:
            diagnostics.bump("rejected.non_positive_quantity")
            continue
        if line.order_status not in config.ORDER_STATUSES:
            diagnostics.bump("rejected.unknown_order_status")
            continue
        if line.ship_date is not None and line.ship_date < line.order_date:
            diagnostics.bump("rejected.ship_before_order")
            continue
        if line.sku not in config.SKUS:
            diagnostics.bump("rejected.unknown_sku")
            continue
        kept.append(line)

    return kept


def validate_market_signals(
    signals: list[MarketSignal], diagnostics: Diagnostics
) -> list[MarketSignal]:
    """Apply the Validation rules from 02-market-and-macro-signals.xml.

    nat_gas_price_usd_mmbtu > 0; date is the first day of a calendar month and
    does not duplicate an existing record.
    """
    kept: list[MarketSignal] = []
    seen: set = set()

    for signal in signals:
        if signal.date is None or not is_month_start(signal.date):
            diagnostics.bump("market.rejected.not_month_start")
            continue
        if signal.date in seen:
            diagnostics.bump("market.rejected.duplicate_month")
            continue
        if (
            signal.nat_gas_price_usd_mmbtu is None
            or signal.nat_gas_price_usd_mmbtu <= 0
        ):
            diagnostics.bump("market.rejected.non_positive_gas_price")
            continue
        seen.add(signal.date)
        kept.append(signal)

    return sorted(kept, key=lambda s: s.date)


# --- documented repairs ---------------------------------------------------


def drop_rows_missing_segment(
    lines: list[OrderLine], diagnostics: Diagnostics
) -> list[OrderLine]:
    """Incident: customer_segment was only added to the OMS export in 2023-05.

    The doc's instruction is explicit — exclude 2023-01..2023-04 from segment
    backtests. Since this model is segment-grained end to end, those rows are
    unusable and are dropped rather than imputed.
    """
    kept: list[OrderLine] = []
    for line in lines:
        if line.customer_segment not in config.SEGMENTS:
            if line.order_date < config.SEGMENT_MISSING_BEFORE:
                diagnostics.bump("repaired.pre_2023_05_missing_segment")
            else:
                diagnostics.bump("rejected.unknown_segment")
            continue
        kept.append(line)
    return kept


def deduplicate_oms_migration(
    lines: list[OrderLine], diagnostics: Diagnostics
) -> list[OrderLine]:
    """Incident: the 2024-11 OMS migration re-emitted ~40 lines under new IDs.

    order_id therefore cannot be trusted as the dedupe key for that window. The
    business key is everything else that identifies the commercial event. It was
    de-duped by hand once; the doc warns it could recur, so it is handled here.
    """
    seen: set = set()
    kept: list[OrderLine] = []

    for line in lines:
        business_key = (
            line.customer_id,
            line.sku,
            line.order_date,
            line.quantity_tonnes,
            line.unit_price_usd,
        )
        if business_key in seen:
            diagnostics.bump("repaired.duplicate_order_line")
            continue
        seen.add(business_key)
        kept.append(line)

    return kept


def report_segment_type_divergence(
    lines: list[OrderLine], diagnostics: Diagnostics
) -> None:
    """Count rows where contract_type disagrees with customer_segment.

    The input doc notes these are "redundant, but a term customer can place a
    spot order". FR-1 names the forecast grain as customer_segment, so that is
    what we aggregate on — but silently absorbing the divergence would hide a
    real modelling question, so it is counted and reported. Open question for
    Dana Whitfield: should a term customer's spot order be forecast as spot?
    """
    divergent = sum(1 for line in lines if line.contract_type != line.customer_segment)
    if divergent:
        diagnostics.bump("note.contract_type_differs_from_segment", divergent)
        diagnostics.note(
            f"{divergent} order lines have contract_type != customer_segment; "
            f"aggregated on customer_segment per FR-1 (open question)"
        )


def clean_order_lines(
    lines: list[OrderLine], diagnostics: Diagnostics
) -> list[OrderLine]:
    """Full arrival pipeline for order lines, in dependency order."""
    lines = validate_order_lines(lines, diagnostics)
    lines = drop_rows_missing_segment(lines, diagnostics)
    lines = deduplicate_oms_migration(lines, diagnostics)
    report_segment_type_divergence(lines, diagnostics)
    diagnostics.bump("accepted.order_lines", len(lines))
    return lines
