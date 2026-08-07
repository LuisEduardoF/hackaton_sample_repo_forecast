"""Tunable constants.

Every value here traces back to a line in `context/`. Where the context docs
explicitly leave something undecided, the constant is marked PLACEHOLDER — it is
a stand-in so the pipeline can run, not a decision anyone has signed off on.
"""

from datetime import date

# --- domain ---------------------------------------------------------------

# context/data/input/01-historical-sales-orders.txt#sku
# MEOH-IG-A is industrial grade; MEOH-FG-B (fuel grade) was added 2025-03.
SKUS = ("MEOH-IG-A", "MEOH-FG-B")

# context/data/input/01-historical-sales-orders.txt#customer_segment
SEGMENTS = ("term", "spot")

# context/data/input/01-historical-sales-orders.txt#region
REGIONS = ("US-GULF", "EU-ARA")

# context/data/input/01-historical-sales-orders.txt#order_status
ORDER_STATUSES = ("fulfilled", "open", "cancelled")

# --- forecast shape -------------------------------------------------------

# FR-1: the current calendar month plus the next two.
HORIZON_MONTHS = 3

# FR-4: every output row carries the version of the model that produced it.
MODEL_VERSION = "2026.08.0"

# How much history the estimator looks at. Not specified in the context docs;
# chosen to span more than one seasonal cycle while staying responsive.
TRAILING_MONTHS = 18

# Minimum months of history before we attempt a residual-based percentile band.
MIN_MONTHS_FOR_RESIDUALS = 8

# --- business rules -------------------------------------------------------

# business/02-metrics-and-targets.txt, Constraints: term contracts carry a
# +/-10% flex band around the nominated volume.
TERM_FLEX_BAND = 0.10

# PLACEHOLDER. product/02-requirements.txt business rule 1 and the output doc's
# Open Questions both leave the cold-start threshold unfixed ("owner: modeling
# team"). Order lines, not months, because that is the unit the rule names.
COLD_START_MIN_ORDER_LINES = 12

# data/input/01-historical-sales-orders.txt, Quality: customer_segment was only
# added to the OMS export in 2023-05, so rows before this are unusable for a
# segment-grain model and are dropped.
SEGMENT_MISSING_BEFORE = date(2023, 5, 1)

# data/input/01-historical-sales-orders.txt, Cadence & Volume: "Spot volume
# roughly doubles in the month before each quarter-end." Used to project the
# blending-mandate flag into forecast months that have no market record yet.
QUARTER_END_RUN_UP_MONTHS = (2, 5, 8, 11)

# --- estimator guardrails -------------------------------------------------

# The downstream industrial index is a leading indicator, not a multiplier we
# trust unboundedly. Clamp its influence on term rows.
TERM_INDEX_ADJUSTMENT_CLAMP = (0.85, 1.15)

# Likewise for the mandate-month uplift learned from spot history.
SPOT_MANDATE_UPLIFT_CLAMP = (1.0, 2.5)

# Fallback percentile spreads (ratios applied to the point estimate) used when
# there is too little history to measure residuals empirically. Spot is much
# wider than term: business/01-problem-and-opportunity.txt calls spot "the
# primary source of forecast error".
DEFAULT_SPREAD = {
    "term": (0.88, 1.00, 1.14),
    "spot": (0.60, 1.00, 1.65),
}

# Cold-start rows are segment-average fallbacks. The output doc already warns
# consumers they are "less accurate"; the band is widened to say so in numbers.
COLD_START_SPREAD = (0.45, 1.00, 1.90)

# The output schema makes all three percentiles non-nullable, so every row has
# to carry a number. This floor keeps a genuinely dormant sku/segment pair from
# emitting a zero that would read as "no data" rather than "no demand".
MIN_FORECAST_TONNES = 1.0

# --- io -------------------------------------------------------------------

# data/input/01-historical-sales-orders.txt, Delivery: sales_orders_YYYYMM.csv
ORDER_FILE_GLOB = "sales_orders_*.csv"
MARKET_SIGNAL_FILENAME = "market_and_macro_signals.xml"
CONTRACT_OVERRIDE_FILENAME = "contract_overrides.csv"

DEFAULT_INPUT_DIR = "data/input"
DEFAULT_OUTPUT_DIR = "data/output"
