"""A queryable view over the monthly market and macro signals.

Kept separate from `forecast.py` because the estimator needs to ask these
questions twice: once for the real forecast months, and once per historical
month while measuring residuals. Both go through the same `as_of` argument, so
a backtest can never accidentally see a signal that had not arrived yet.
"""

from __future__ import annotations

from datetime import date
from statistics import fmean

from . import config
from .dates import add_months
from .models import MarketSignal


class MarketContext:
    def __init__(self, signals: list[MarketSignal]):
        self.signals = sorted(signals, key=lambda s: s.date)
        self.by_month = {signal.date: signal for signal in self.signals}

    def has_record(self, month: date) -> bool:
        return month in self.by_month

    def latest_on_or_before(self, month: date) -> MarketSignal | None:
        candidates = [s for s in self.signals if s.date <= month]
        return candidates[-1] if candidates else None

    def index_adjustment(self, as_of_month: date) -> float:
        """Term-demand multiplier from the downstream industrial index.

        The index is described as "a leading indicator for term-customer
        demand", so a reading above its own recent average nudges the term
        forecast up and vice versa. Clamped, because it is an indicator and not
        a demand curve.
        """
        latest = self.latest_on_or_before(as_of_month)
        if latest is None:
            return 1.0

        window_start = add_months(as_of_month, -12)
        recent = [
            s.downstream_industrial_index
            for s in self.signals
            if window_start <= s.date <= as_of_month
        ]
        if len(recent) < 3:
            return 1.0

        baseline = fmean(recent)
        if baseline <= 0:
            return 1.0

        low, high = config.TERM_INDEX_ADJUSTMENT_CLAMP
        return min(max(latest.downstream_industrial_index / baseline, low), high)

    def mandate_expected(self, month: date) -> bool:
        """Whether `month` is expected to sit inside a mandate compliance window.

        Forecast months are in the future, so the hand-maintained mandate
        calendar usually has no record for them. The documented seasonal pattern
        — spot volume roughly doubling in the month before each quarter-end —
        stands in for the missing calendar entry. This is exactly the kind of
        best-effort handling the input doc's Quality section warns is needed:
        that calendar has not been audited since 2025-01.
        """
        signal = self.by_month.get(month)
        if signal is not None:
            return signal.blending_mandate_flag
        return month.month in config.QUARTER_END_RUN_UP_MONTHS

    def is_stale_for(self, month: date) -> bool:
        """Business rule 4: no market record for the current month at run time.

        The rule is explicit that this does not block the refresh — forecast
        with the most recent signal available and flag the output rows.
        """
        return not self.has_record(month)
