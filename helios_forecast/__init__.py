"""Helios Chemical Co. — 3-month rolling methanol demand forecast.

Reference implementation of the system described in `context/`:

    context/business/01-problem-and-opportunity.txt   why this exists
    context/business/02-metrics-and-targets.txt       KPIs and constraints
    context/product/01-scope-and-vision.txt           scope, personas, journeys
    context/product/02-requirements.txt               FR-1..FR-7, NFR-1..NFR-4
    context/data/input/01-historical-sales-orders.txt CSV order lines
    context/data/input/02-market-and-macro-signals.xml market/macro signals
    context/data/output/01-demand-forecast-3-month.xml the artefact produced here

Standard library only, by design: `context/business/02-metrics-and-targets.txt`
records "no dedicated budget line" for this work.
"""

__version__ = "0.1.0"
