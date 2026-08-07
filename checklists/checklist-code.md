# Code Checklist

Generated from the `business/` and `product/` context documents. Do not hand-edit to close a gap — fix the source context doc and regenerate instead.

**Source documents inventoried** (`context/`, generated 2026-08-07):

| Document | Title | Owner | Status |
| --- | --- | --- | --- |
| `business/01-problem-and-opportunity.txt` | Why Helios Chemical Co. needs a 3-month demand forecast | Marta Lindqvist, VP Sales & Operations Planning | `draft` |
| `business/02-metrics-and-targets.txt` | Success metrics, stakeholders, constraints & risks | Marta Lindqvist, VP Sales & Operations Planning | `draft` |
| `product/01-scope-and-vision.txt` | Scope, personas, and journeys for the demand forecast | Sanjay Patel, PM Sales Ops Analytics | `draft` |
| `product/02-requirements.txt` | Functional & non-functional requirements, rules, and acceptance criteria | Sanjay Patel, PM Sales Ops Analytics | `draft` |

> **Every source document is `draft`.** No `reviewed` or `authoritative` document exists in `business/` or `product/`, so *every* item below carries the caveat "per draft doc — confirm before building". Each citation is marked `— draft` as a reminder.

---

## Functional requirements

- [ ] `must` — FR-1: produce a forecast for each of the next 3 calendar months at SKU × customer-segment grain (segments: `term-contract`, `spot`) (source: product/02-requirements.txt — draft)
- [ ] `must` — FR-2: every forecasted month carries a p10, p50 and p90 quantity in metric tonnes, never a single point value (source: product/02-requirements.txt — draft)
- [ ] `must` — FR-3: forecast refreshes on the 1st business day of every month, consuming all orders recorded through the last day of the prior month (source: product/02-requirements.txt — draft)
- [ ] `must` — FR-4: every output row includes the model version and the generation timestamp (source: product/02-requirements.txt — draft)
- [ ] `should` — FR-5: a Demand Planner can attach a free-text annotation to a specific SKU/segment/month row without altering the underlying forecast number (source: product/02-requirements.txt — draft)
- [ ] `should` — FR-6: the forecast is re-computable on demand outside the monthly cadence when a known market event occurs (e.g. a blending-mandate change) (source: product/02-requirements.txt — draft)
- [ ] `could` — FR-7: expose feature importance or a plain-language explanation of what drove a given month's forecast, to help the Demand Planner investigate large swings (source: product/02-requirements.txt — draft)
- [ ] `must` (scope) — produce a low/mid/high (p10/p50/p90) range per forecasted month, refreshed on the 1st business day of each month (source: product/01-scope-and-vision.txt — draft)
- [ ] `must` (scope) — surface the forecast in a form Sales Ops and Plant Scheduling can consume without querying the model directly (table/dashboard export) (source: product/01-scope-and-vision.txt — draft)
- [ ] `must` (scope) — allow a Demand Planner to record a qualitative override or annotation on a given month's forecast, **with a reason** (source: product/01-scope-and-vision.txt — draft)

## Business rules & edge cases

- [ ] Cold start — a new customer with no order history falls back to the customer-segment average for that SKU rather than producing no forecast, and the row is flagged `cold-start` in the output (source: product/02-requirements.txt — draft)
- [ ] Contract renewal step-change — when a term customer's contract is known to renew at a different nominated volume inside the 3-month window, months after the renewal date use the new contracted volume, not a naive extrapolation of past orders (source: product/02-requirements.txt — draft)
- [ ] Plant downturn / planned maintenance — the model does **not** model supply-side constraints; it covers demand only (source: product/02-requirements.txt — draft)
- [ ] Missing or late market-data feed — if the monthly market-signal update has not arrived by the refresh date, still produce a forecast from the most recent available signal and flag the row as using stale market data (source: product/02-requirements.txt — draft)
- [ ] Month-over-month comparison — the forecast surface must let the Demand Planner compare new 3-month numbers against last month's forecast for the same target months, and support investigating any number that moved more than ±15% month over month (source: product/01-scope-and-vision.txt, Journey A — draft)
- [ ] Exception handling — when mid-month actuals track outside the published p10–p90 band and no known cause explains it, the event is logged as a model miss for the next retraining review (source: product/01-scope-and-vision.txt, Journey B — draft)

## Acceptance criteria

- [ ] Backtesting on the trailing 12 months shows MAPE ≤ 12% at the p50 level — verifies FR-1/FR-2 (source: product/02-requirements.txt — draft)
- [ ] In backtesting, the actual falls within the p10–p90 band at least 80% of the time — verifies FR-1/FR-2 (source: product/02-requirements.txt — draft)
- [ ] For 3 consecutive monthly cycles, the forecast is published before end of day on the 1st business day of the month — verifies FR-3 (source: product/02-requirements.txt — draft)
- [ ] A Demand Planner can add, edit and view an annotation through the dashboard without engineering support — verifies FR-5 (source: product/02-requirements.txt — draft)
- [ ] Each business rule / edge case above has at least one historical or synthetic example in the backtest set where the rule is shown to produce the expected output — verifies "Business rules & edge cases" (source: product/02-requirements.txt — draft)

## Non-functional requirements

- [ ] NFR-1 — refresh cadence monthly, published within 1 business day of month start (source: product/02-requirements.txt — draft)
- [ ] NFR-2 — a full 3-month forecast for all SKUs and segments completes generation within 4 hours of the monthly trigger, leaving review time before Plant Scheduling's planning meeting (source: product/02-requirements.txt — draft)
- [ ] NFR-3 — forecast history retained for at least 24 months so forecast-vs-actual accuracy can be backtested (source: product/02-requirements.txt — draft)
- [ ] NFR-4 — privacy: customer identity and negotiated pricing are commercially sensitive; forecast outputs are aggregated to customer-segment level and must not expose individual customer volumes outside Sales Ops (source: product/02-requirements.txt — draft)
- [ ] Consistency for FP&A — the forecast must be consistent month to month, with no wild swings between refreshes that lack an explanation (source: product/01-scope-and-vision.txt, Personas — draft)
- [ ] Actionable uncertainty — the p10–p90 band must be narrow enough for the Plant Scheduler to act on, since that is their primary adoption criterion (source: product/01-scope-and-vision.txt, Personas — draft)

## Interfaces & dependencies

- [ ] Forecast dashboard / table export consumable by Sales Ops and Plant Scheduling without direct model access (source: product/01-scope-and-vision.txt — draft)
- [ ] Annotation surface — add/edit/view a free-text annotation with a reason on a SKU/segment/month row, self-service for the Demand Planner (source: product/02-requirements.txt FR-5 + product/01-scope-and-vision.txt — draft)
- [ ] On-demand re-computation trigger, separate from the scheduled monthly run (source: product/02-requirements.txt FR-6 — draft)
- [ ] Publication notice to the Demand Planner on the 1st business day when a new forecast has been published (source: product/01-scope-and-vision.txt, Journey A step 1 — draft)
- [ ] Ingest the Order Management System (OMS) export — dependency owned by the IT / Sales Ops systems team (source: product/01-scope-and-vision.txt, Dependencies — draft)
- [ ] Ingest the market-data feed — currently a manually updated spreadsheet; automating it is a stated dependency for a reliable monthly refresh (source: product/01-scope-and-vision.txt, Dependencies — draft)
- [ ] Publish into the BI/dashboard tool that will host the forecast (tool not yet selected) (source: product/01-scope-and-vision.txt, Dependencies — draft)
- [ ] Distribute the forecast to Plant Scheduling and FP&A after the Demand Planner's monthly review (source: product/01-scope-and-vision.txt, Journey A step 4 — draft)

## Constraints (from business context)

- [ ] Budget — no dedicated budget line; the project runs within the existing Sales Ops Analytics team's headcount (source: business/02-metrics-and-targets.txt — draft)
- [ ] Timeline — the model must be validated and adopted before the Q1 2027 production planning cycle starts on 2026-12-01 (source: business/02-metrics-and-targets.txt — draft)
- [ ] Plant operations — the plant needs ~6 weeks' notice to change production rate meaningfully; this fixes the 3-month horizon and the monthly (not weekly) refresh cadence (source: business/02-metrics-and-targets.txt — draft)
- [ ] Granularity — monthly only; weekly or daily granularity is explicitly out of scope because the plant cannot act on anything finer (source: product/01-scope-and-vision.txt + business/02-metrics-and-targets.txt — draft)
- [ ] Out of scope — no pricing or procurement optimization (what price to sell at, when to buy natural-gas feedstock) (source: product/01-scope-and-vision.txt — draft)
- [ ] Out of scope — no automated production-rate control; the forecast informs a human decision and must not drive the plant (source: product/01-scope-and-vision.txt — draft)
- [ ] Deferred — do not build a separate spot-customer sub-model in this phase (source: product/01-scope-and-vision.txt — draft)
- [ ] Deferred — do not forecast at individual-customer grain in this phase; customer-segment grain only (source: product/01-scope-and-vision.txt — draft)
- [ ] Contractual — term-customer contracts specify monthly nominated volumes with a ±10% flex band; forecast evaluation must be against that band, not against exact nominations (source: business/02-metrics-and-targets.txt — draft)
- [ ] Regulatory — a meaningful share of spot demand depends on biodiesel blending mandates set outside Helios's control; a mandate change can shift demand faster than the model can be retrained (source: business/02-metrics-and-targets.txt — draft)
- [ ] Adoption gate — Plant Ops (Dev Anand) has veto power over production-scheduling cadence changes and must sign off that the forecast is usable at monthly granularity (source: business/02-metrics-and-targets.txt — draft)
- [ ] Methodology approval — Marta Lindqvist is final approver of forecast methodology and go-live; Priya Chandrasekaran (FP&A) must be informed of any methodology change affecting the confidence interval reported to Finance (source: business/02-metrics-and-targets.txt — draft)
- [ ] Role change — Account Managers move from supplying raw numbers to supplying qualitative overrides/context once the model is live (source: business/02-metrics-and-targets.txt — draft)
- [ ] Business targets the implementation is measured against: forecast MAPE ≤ 12% (baseline ~28%), stockout rate ≤ 1% of months (baseline ~6%), spot-market discount sales ≤ 1.5% of annual revenue (baseline ~3.5%), finished-goods working capital ≤ 12 days (baseline ~18 days) (source: business/02-metrics-and-targets.txt — draft)
- [ ] Documented risk — natural-gas feedstock price volatility can shift Helios's production economics independently of customer demand and confound the demand signal (likelihood: medium) (source: business/02-metrics-and-targets.txt — draft)
- [ ] Documented risk — a new or lost large term customer causes a volume step-change the model has no history for (likelihood: low-medium, ~1 event every 12–18 months) (source: business/02-metrics-and-targets.txt — draft)
- [ ] Documented risk — blending-mandate changes shift spot-demand seasonality faster than the training window captures (likelihood: medium) (source: business/02-metrics-and-targets.txt — draft)
- [ ] Documented assumption — at least 24 months of reasonably complete order history is available; if wrong, the cold-start period is longer than planned (source: business/02-metrics-and-targets.txt — draft)

## Gaps

- [ ] ⚠ gap — all four `business/`/`product/` documents are status `draft`; none is `reviewed` or `authoritative`, so every requirement above must be confirmed before build (source: business/01, business/02, product/01, product/02)
- [ ] ⚠ gap — no acceptance criteria are documented for FR-4 (model version + timestamp), FR-6 (on-demand recompute) or FR-7 (explainability); `product/02-requirements.txt` section 4 covers only FR-1/FR-2, FR-3, FR-5 and the business rules
- [ ] ⚠ gap — no acceptance criteria or verification method is documented for any non-functional requirement (NFR-1 cadence, NFR-2 4-hour latency, NFR-3 24-month retention, NFR-4 privacy) — should have been in `product/02-requirements.txt` section 4
- [ ] ⚠ gap — no access-control or enforcement mechanism is documented for NFR-4's "must not expose individual customer volumes outside of Sales Ops"; should have been in `product/02-requirements.txt` or an interfaces document
- [ ] ⚠ gap — no interface specification exists: no screens, wireframes, mockups or API contract for the forecast dashboard or the annotation surface, although `context/README.md` lists Interfaces as expected `product/` content
- [ ] ⚠ gap — the notification mechanism behind Journey A step 1 ("receives notice that a new forecast has been published") is not specified anywhere in `product/`
- [ ] ⚠ gap — no persistence or schema is documented for Demand Planner annotations (FR-5); they appear in no `product/` interface doc and in no `data/output/` schema
- [ ] ⚠ gap — availability, throughput and localisation non-functional requirements are absent; `context/README.md` lists them as expected `product/` content and `product/02-requirements.txt` covers only cadence, latency, retention and privacy
- [ ] ⚠ gap — the BI tool that will host the forecast dashboard is not selected (owner: Sanjay Patel) (source: product/01-scope-and-vision.txt, Open Questions)
- [ ] ⚠ gap — whether the Plant Scheduler can see the Demand Planner's annotations, or only the numeric forecast, is undecided (source: product/01-scope-and-vision.txt, Open Questions)
- [ ] ⚠ gap — the threshold for "recent enough" contract-renewal knowledge (how many months out Sales must log a renewal for the model to use it) is undefined; the contract-renewal edge case cannot be implemented deterministically without it (owner: Sanjay Patel) (source: product/02-requirements.txt, Open Questions)
- [ ] ⚠ gap — FR-7 (explainability) is not yet prioritized against the 2026-12-01 deadline (source: product/02-requirements.txt, Open Questions)
- [ ] ⚠ gap — no decision on whether a missed forecast (actual outside the p10–p90 band) triggers a mandatory model review or is only logged; Journey B's "logged as a model miss" has no defined downstream process (source: business/02-metrics-and-targets.txt, Open Questions)
- [ ] ⚠ gap — whether the forecast should eventually split spot-customer demand into its own sub-model is undecided, and no decision date is set (source: business/01-problem-and-opportunity.txt, Open Questions)
- [ ] ⚠ gap — whether there is budget for a third-party downstream-industrial-production index, versus relying on the public index, is undecided (owner: Finance, no decision date) (source: business/01-problem-and-opportunity.txt, Open Questions)
- [ ] ⚠ gap — the numeric success targets (MAPE, stockout rate, discount sales, working capital) are Sales Ops working estimates not yet ratified by Finance; treat as directional until Priya Chandrasekaran signs off (source: business/02-metrics-and-targets.txt)
- [ ] ⚠ gap — the cost of inaction (2–4% of annual revenue) is an unaudited internal Finance working estimate, so the project's stated business case is unverified (source: business/01-problem-and-opportunity.txt)
- [ ] ⚠ gap — no competition & alternatives document exists in `business/` (including the "do nothing" and manual-workaround baselines beyond the current spreadsheet), although `context/README.md` lists it as expected content
- [ ] ⚠ gap — no glossary document exists in `business/`, although `context/README.md` lists one as expected content (terms such as MTBE, transesterification, nomination, offtake, flex band and MAPE are used across the docs)
