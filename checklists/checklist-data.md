# Data Checklist

Generated from the `data/input/` and `data/output/` context documents. Do not hand-edit to close a gap — fix the source context doc and regenerate instead.

**Source documents inventoried** (`context/`, generated 2026-08-07):

| Document | Title | Owner | Status |
| --- | --- | --- | --- |
| `data/input/01-historical-sales-orders.txt` | Historical sales orders (input dataset) | Dana Whitfield, Sales Ops Systems Analyst | `draft` |
| `data/input/02-market-and-macro-signals.xml` | Market and macro signals (input dataset) | Priya Chandrasekaran, FP&A Lead | `draft` |
| `data/output/01-demand-forecast-3-month.xml` | 3-month rolling demand forecast (output artefact) | Sanjay Patel, PM Sales Ops Analytics | `draft` |

> **Every data document is `draft`.** No `reviewed` or `authoritative` data document exists, so every item below must be confirmed against the real source before it is treated as settled. Each citation is marked `— draft` as a reminder.

---

## Input: Historical sales orders (source: data/input/01-historical-sales-orders.txt — draft)

### Schema fields

- [ ] Schema field `order_id` (`string`, nullable: n) validated against real data — unique order-line identifier, e.g. `SO-2026-004821`
- [ ] Schema field `customer_id` (`string`, nullable: n) validated against real data — anonymized internal customer code, not the legal name, e.g. `CUST-0143`
- [ ] Schema field `customer_segment` (`string`, nullable: n) validated against real data — `term` | `spot`
- [ ] Schema field `sku` (`string`, nullable: n) validated against real data — `MEOH-IG-A` (industrial grade); `MEOH-FG-B` (fuel grade) exists only from 2025-03 onward
- [ ] Schema field `order_date` (`date`, `YYYY-MM-DD`, nullable: n) validated against real data — date the order was placed/nominated
- [ ] Schema field `ship_date` (`date`, `YYYY-MM-DD`, nullable: y) validated against real data — null for orders not yet fulfilled
- [ ] Schema field `quantity_tonnes` (`decimal`, metric tons, nullable: n) validated against real data — ordered quantity
- [ ] Schema field `unit_price_usd` (`decimal`, USD/tonne, nullable: n) validated against real data — negotiated per-order-line price
- [ ] Schema field `contract_type` (`string`, nullable: n) validated against real data — `term` | `spot`; redundant with `customer_segment` today but kept separate because a term customer can place a spot order
- [ ] Schema field `region` (`string`, nullable: n) validated against real data — delivery region code, e.g. `US-GULF`, `EU-ARA`
- [ ] Schema field `order_status` (`string`, nullable: n) validated against real data — `fulfilled` | `open` | `cancelled`

### Validation rules

- [ ] Validation rule: `quantity_tonnes` must be > 0 — enforced on arrival
- [ ] Validation rule: `order_status` must be one of `fulfilled` / `open` / `cancelled` — enforced on arrival
- [ ] Validation rule: `ship_date`, when present, must be >= `order_date` — enforced on arrival
- [ ] Validation rule: every row must have a non-null `order_id` and `customer_id` — enforced on arrival

### Delivery, cadence & keys

- [ ] Delivery contract honoured: CSV, UTF-8, comma-delimited, header row included, no compression; file naming `sales_orders_YYYYMM.csv`, one file per month, one row per order line
- [ ] Transport: pipeline picks the file up from the internal file share (monthly scheduled SQL-view → flat-file export from the OMS, not a live API in this phase)
- [ ] Cadence: extracted monthly on the 1st business day, covering all orders through the last calendar day of the prior month — matches the forecast refresh trigger
- [ ] Volume: ~900–1,300 order lines per month across all customers and SKUs, growing ~8% year over year — alert if a delivered file falls outside this range
- [ ] Seasonality: spot-segment order volume roughly doubles in the month before each calendar quarter-end (biodiesel blending-mandate compliance) — confirm this pattern is present in the real history before modelling on it
- [ ] Keys: primary key `order_id` (uniqueness enforced by the OMS); grain is one row = one order line (one customer, one SKU, one `order_date`)
- [ ] Foreign key: `customer_id` joins to a customer reference table — see Gaps, that table is not documented in `context/`
- [ ] Join path: join the calendar month of `order_date` to `data/input/02-market-and-macro-signals.xml#date` to align demand with market conditions at order time

### Quality & history

- [ ] Known gap handled: order lines for 2023-01 through 2023-04 are missing `customer_segment` (field added to the OMS in 2023-05); exclude those 4 months from segment-level backtesting
- [ ] Duplicate check: none known today (`order_id` unique), but the 2024-11 OMS migration duplicated ~40 order lines under different `order_id` values; keep a duplicate detection check in case a similar issue recurs on the next OMS upgrade
- [ ] History: data available from 2022-01 onward (24+ months); confirm the assumption of ≥24 months of reasonably complete history holds on the real export
- [ ] Late arrivals: late-entered order lines (<1% of lines) are counted in the month they were entered, not the month they were placed — confirm the pipeline does not re-attribute them
- [ ] Retroactive corrections: orders are not corrected retroactively except for the 2024-11 de-duplication — confirm no other retroactive restatement exists

### Sensitivity

- [ ] Sensitivity: `customer_id` and `unit_price_usd` are commercially sensitive (customer-specific pricing) — classified and access-restricted per the doc
- [ ] Sensitivity: the file must not be shared outside Sales Ops and the forecasting team without Dana Whitfield's sign-off — enforced in storage and downstream distribution

### Sample

- [ ] Documented sample matches the real source — note the sample is explicitly fabricated/illustrative (5 rows, fabricated customer IDs and prices), so verify field order, delimiters and value domains against a real export

---

## Input: Market and macro signals (source: data/input/02-market-and-macro-signals.xml — draft)

### Schema fields

- [ ] Schema field `date` (`date`, `YYYY-MM-01`, nullable: n) validated against real data — first day of the calendar month the record describes
- [ ] Schema field `nat_gas_price_usd_mmbtu` (`decimal`, USD per MMBtu, nullable: n) validated against real data — monthly average Henry Hub natural-gas spot price; Helios's primary feedstock cost
- [ ] Schema field `downstream_industrial_index` (`decimal`, index base 100 = Jan 2020, nullable: n) validated against real data — composite production index for formaldehyde/MTBE/acetic-acid manufacturing; leading indicator for term-customer demand
- [ ] Schema field `blending_mandate_flag` (`boolean`, nullable: n) validated against real data — true for months within 30 days of a known biodiesel blending-mandate compliance deadline
- [ ] Schema field `notes` (`string`, nullable: y) validated against real data — free-text analyst notes for the month

### Validation rules

- [ ] Validation rule: `nat_gas_price_usd_mmbtu` must be greater than 0 — enforced on arrival
- [ ] Validation rule: `date` must be the first day of a calendar month and must not duplicate an existing record — enforced on arrival

### Delivery, cadence & keys

- [ ] Delivery contract honoured: XML, one record per calendar month, compiled manually from three public/subscription sources into a shared spreadsheet (not an automated feed)
- [ ] Cadence: compiled by the 3rd business day of the month, after the prior month's natural-gas index is final
- [ ] Cadence conflict handled: the feed lands on the 3rd business day but the forecast refreshes on the 1st business day, so the stale-market-data path (`used_stale_market_data`) is the normal case in a month where the feed has not yet arrived (cross-ref: product/02-requirements.txt business rules)
- [ ] Keys: primary key `date`; grain is one row per calendar month
- [ ] Join path: join on the calendar month of `data/input/01-historical-sales-orders.txt#order_date` to this record's `date`

### Quality & history

- [ ] Quality: the `blending_mandate_flag` calendar is hand-maintained and has not been audited against the actual regulatory calendar since 2025-01 — treat as best-effort and re-audit before relying on it for spot-segment forecasts
- [ ] Quality: no missing months since the feed's inception (2022-01) — keep the manual per-cycle completeness check
- [ ] History: coverage starts 2022-01-01
- [ ] History: the source revises the natural-gas price for up to 5 business days after month-end, but Helios snapshots on the 3rd business day and never re-updates retroactively — confirm the pipeline preserves the snapshot rather than refreshing it

### Sensitivity

- [ ] Sensitivity: no customer or pricing data in this file; all fields are public or subscription market data — the only restriction is the subscription's normal usage licence for `downstream_industrial_index`, which must be respected in redistribution

### Sample

- [ ] Documented sample matches the real source — verify the 4 sample records (2026-03 through 2026-06) against the real spreadsheet compilation

---

## Output: 3-month rolling demand forecast (source: data/output/01-demand-forecast-3-month.xml — draft)

### Schema fields

- [ ] Schema field `sku` (`string`, nullable: n) implemented — same domain as `data/input/01-historical-sales-orders.txt#sku`
- [ ] Schema field `customer_segment` (`string`, nullable: n) implemented — `term` or `spot`, same domain as `data/input/01-historical-sales-orders.txt#customer_segment`
- [ ] Schema field `forecast_month` (`date`, `YYYY-MM-01`, nullable: n) implemented — first day of the calendar month being forecast, one of the 3 months in the current rolling window
- [ ] Schema field `forecast_quantity_p10_tonnes` (`decimal`, metric tons, nullable: n) implemented — low (10th percentile) estimate
- [ ] Schema field `forecast_quantity_p50_tonnes` (`decimal`, metric tons, nullable: n) implemented — median estimate; the number FP&A uses for revenue planning
- [ ] Schema field `forecast_quantity_p90_tonnes` (`decimal`, metric tons, nullable: n) implemented — high (90th percentile) estimate
- [ ] Schema field `is_cold_start` (`boolean`, nullable: n) implemented — true when the sku/segment combination has insufficient order history and falls back to a segment average
- [ ] Schema field `used_stale_market_data` (`boolean`, nullable: n) implemented — true when the market-signal input had not been updated for the current month at generation time
- [ ] Schema field `model_version` (`string`, nullable: n) implemented — e.g. `2026.08.0`
- [ ] Schema field `generated_at` (`datetime`, UTC, nullable: n) implemented — timestamp the forecast row was generated

### Derivation (lineage to `data/input/`)

- [ ] Derivation: `forecast_quantity_p10_tonnes` / `p50` / `p90` = trailing order history for the matching sku + customer_segment, adjusted by market signals — from `quantity_tonnes` (traced to data/input/01-historical-sales-orders.txt), `downstream_industrial_index` for term-segment rows and `blending_mandate_flag` for spot-segment rows (traced to data/input/02-market-and-macro-signals.xml). The exact model form is deliberately unspecified — the doc records lineage, not model internals
- [ ] Derivation: `is_cold_start` = true when the historical order lines for the sku + customer_segment pair fall below a minimum threshold (traced to data/input/01-historical-sales-orders.txt; threshold value is a gap, see below)
- [ ] Derivation: `used_stale_market_data` = true when there is no record for the current `forecast_month` at generation time (traced to data/input/02-market-and-macro-signals.xml#date)
- [ ] Derivation: `sku` = same value domain as `data/input/01-historical-sales-orders.txt#sku` — verify no SKU appears in the output that does not exist in the input
- [ ] Derivation: `customer_segment` = same value domain as `data/input/01-historical-sales-orders.txt#customer_segment` (`term`, `spot`)
- [ ] Derivation: `forecast_month` = the 3 calendar months of the current rolling window relative to the generation date (rule from product/02-requirements.txt FR-1/FR-3, not from an input field)

### Aggregation & grain

- [ ] Grain: one row = one (`sku`, `customer_segment`, `forecast_month`) combination; with 2 SKUs, 2 segments and a 3-month window a full monthly refresh produces exactly 12 rows — assert the row count per refresh

### Cadence, SLA & destination

- [ ] Cadence: published monthly on the 1st business day of the month (cross-ref: product/02-requirements.txt FR-3, NFR-1)
- [ ] SLA: available within 4 hours of the monthly generation trigger; if late, Plant Scheduling falls back to the prior month's forecast until the new one is ready — the fallback path must be supported
- [ ] Format & destination: XML export, mirrored into a BI dashboard table (tool not yet selected)
- [ ] Destination: also archived as a dated file for backtesting
- [ ] Consumers served: Plant Scheduler (production-rate planning), Demand Planner (review + annotation), FP&A Analyst (p50 for revenue forecasting)

### Quality guarantees

- [ ] Quality guarantee: backtested MAPE at p50 ≤ 12% (cross-ref: business/02-metrics-and-targets.txt, Success Metrics)
- [ ] Quality guarantee: actuals fall within the p10–p90 band at least 80% of the time in backtesting (cross-ref: product/02-requirements.txt, Acceptance Criteria)
- [ ] Ordering invariant: verify p10 ≤ p50 ≤ p90 holds on every row, consistent with the sample rows in the document

### Known limitations (must be communicated to consumers)

- [ ] Known limitation: cold-start rows (`is_cold_start = true`) are segment-average fallbacks and are less accurate than rows with full order history
- [ ] Known limitation: the model forecasts demand only; it does not model supply-side constraints such as planned plant maintenance
- [ ] Known limitation: the model does not capture force-majeure supply shocks (e.g. a competitor plant outage redirecting demand to Helios)

### Versioning

- [ ] Versioning rule: schema changes are communicated to Plant Scheduling and FP&A at least one monthly cycle in advance, via the Sales Ops Analytics team
- [ ] Versioning rule: `model_version` increments whenever the underlying model (not just the schema) changes, so consumers can filter backtests by version

### Sample

- [ ] Documented sample matches the real output — verify the 4 sample rows for `forecast_month = 2026-09-01` (including the `MEOH-FG-B` / `spot` cold-start row) against a real generated export

---

## Gaps

- [ ] ⚠ gap — all three data documents (`data/input/01`, `data/input/02`, `data/output/01`) are status `draft`; no data document is `reviewed` or `authoritative`
- [ ] ⚠ gap — output field `model_version` has no derivation rule and traces to no input field or documented constant; the `<derivation>` section of `data/output/01-demand-forecast-3-month.xml` covers only the percentile fields, `is_cold_start` and `used_stale_market_data`
- [ ] ⚠ gap — output field `generated_at` has no derivation rule and traces to no input field or documented constant, same section
- [ ] ⚠ gap — the minimum order-history threshold that sets `is_cold_start` is not fixed (owner: modeling team), so the field cannot be implemented deterministically (source: data/output/01-demand-forecast-3-month.xml, Open Questions)
- [ ] ⚠ gap — the customer reference table (`customer_id` → region, industry, contract start/end dates) that `data/input/01`'s foreign key points at is not documented in `context/`; it needs its own `data/input/` document (source: data/input/01-historical-sales-orders.txt, Open Questions)
- [ ] ⚠ gap — no dataset or schema is documented anywhere in `data/` for Demand Planner annotations, although product/02-requirements.txt FR-5 requires storing free-text annotations against a SKU/segment/month row
- [ ] ⚠ gap — `data/input/01`'s sample is 5 fabricated rows; `context/README.md` asks for a 10–20 row anonymised excerpt, so the sample cannot be used to verify the real field domains
- [ ] ⚠ gap — `data/input/02`'s sample is 4 records; `context/README.md` asks for a 10–20 row excerpt
- [ ] ⚠ gap — `data/input/01` states no validation rules for the value domains of `customer_segment`, `contract_type`, `sku` or `region`, nor any range/sanity rule for `unit_price_usd` or `order_date`; only 4 rules are documented
- [ ] ⚠ gap — `data/input/02` states no validation rules for `downstream_industrial_index` or `blending_mandate_flag`, and no month-continuity (no-missing-month) rule, despite the doc relying on manual completeness checks
- [ ] ⚠ gap — `data/output/01` documents no reconciliation check against the inputs; its quality guarantees cover forecast accuracy (MAPE, band coverage) only, with no tolerance for reconciling forecast volumes against actual order volumes
- [ ] ⚠ gap — `data/output/01` has no sensitivity/classification section, even though product/02-requirements.txt NFR-4 requires that outputs not expose individual customer volumes outside Sales Ops; the output's own classification and access rules are undocumented
- [ ] ⚠ gap — `data/output/01` states no retention or archival policy for the dated archive files; the 24-month retention requirement appears only in product/02-requirements.txt NFR-3
- [ ] ⚠ gap — whether FP&A should receive p10/p90 as well as p50, or p50 only, is undecided (source: data/output/01-demand-forecast-3-month.xml, Open Questions)
- [ ] ⚠ gap — automating the market-signal feed (replacing the manual spreadsheet compilation) is not scheduled, so reliable monthly refresh is unbacked (owner: Priya Chandrasekaran / IT) (source: data/input/02-market-and-macro-signals.xml, Open Questions)
- [ ] ⚠ gap — whether to add a fourth market signal (a methanol futures curve, if licensable) is undecided (source: data/input/02-market-and-macro-signals.xml, Open Questions)
- [ ] ⚠ gap — whether `data/input/01` moves from monthly CSV export to a near-real-time feed is undecided (owner: Dana Whitfield / IT) (source: data/input/01-historical-sales-orders.txt, Open Questions)
- [ ] ⚠ gap — compression for `data/input/01` is undecided (gzip under consideration as volume grows) (source: data/input/01-historical-sales-orders.txt, Open Questions)
- [ ] ⚠ gap — the `blending_mandate_flag` calendar is unaudited against the real regulatory calendar since 2025-01, so a spot-segment driver input has no verified ground truth (source: data/input/02-market-and-macro-signals.xml, Quality)
