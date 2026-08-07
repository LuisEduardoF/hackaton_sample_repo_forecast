# Data Checklist

Generated from the `data/input/` and `data/output/` context documents. Do not hand-edit to close a gap — fix the source context doc and regenerate instead.

**Context inventory (context folder: `context/`)**

| Folder | Dataset documents found |
| --- | --- |
| `data/input/` | none (empty — `.gitkeep` only) |
| `data/output/` | none (empty — `.gitkeep` only) |

No input or output dataset is documented. There is therefore **no schema field, validation rule, sensitivity classification, derivation rule, quality guarantee, or versioning rule to check**. Every item below is a gap: something `context/README.md` requires a dataset document to state, that no document states. No schema field has been inferred from the repository source code or from any previous checklist.

## Input datasets

- [ ] ⚠ gap — `context/data/input/` is empty (`.gitkeep` only): no dataset that goes INTO the system is documented, so the set of inputs is itself unknown. Expected one document per source dataset, `01-<source-name>.<pdf|txt|xml>`, … (source: context/README.md § `data/input/`)
- [ ] ⚠ gap — No input **schema** documented (per field: name, type, unit, nullability, example value, plain-language meaning), so no field can be validated against real data (source: context/README.md § `data/input/`)
- [ ] ⚠ gap — No input **validation rules** documented — nothing states what must be true on arrival for data to be accepted (source: context/README.md § `data/input/`)
- [ ] ⚠ gap — No input **sensitivity** classification documented (PII/PHI/financial fields, retention limits, masking requirements, licence or usage restrictions), so no masking or handling rule can be enforced (source: context/README.md § `data/input/`)
- [ ] ⚠ gap — No input **sample** (10–20 anonymised rows) documented, so nothing can be reconciled against the real source (source: context/README.md § `data/input/`)
- [ ] ⚠ gap — No input **source** documented (system of record, owner, how it is obtained: API, export, upload, stream, scrape) (source: context/README.md § `data/input/`)
- [ ] ⚠ gap — No input **delivery** documented (format, encoding, compression, transport, file naming) (source: context/README.md § `data/input/`)
- [ ] ⚠ gap — No input **cadence & volume** documented (frequency, arrival window, row/byte volume, expected growth, seasonality) (source: context/README.md § `data/input/`)
- [ ] ⚠ gap — No input **keys & relationships** documented (primary keys, foreign keys, join paths, grain of one row) (source: context/README.md § `data/input/`)
- [ ] ⚠ gap — No input **quality** profile documented (known gaps, duplicates, typical error rates, historical incidents, how bad rows arrive) (source: context/README.md § `data/input/`)
- [ ] ⚠ gap — No input **history** documented (how far back data goes, retroactive corrections, late-arriving record behaviour) (source: context/README.md § `data/input/`)

## Output datasets

- [ ] ⚠ gap — `context/data/output/` is empty (`.gitkeep` only): no dataset, report, or model artefact the system PRODUCES is documented, so the set of outputs is itself unknown. Expected one document per delivered output, `01-<output-name>.<pdf|txt|xml>`, … (source: context/README.md § `data/output/`)
- [ ] ⚠ gap — No output **schema** documented (per field: name, type, unit, nullability, example value, plain-language meaning), so no output field can be implemented or checked (source: context/README.md § `data/output/`)
- [ ] ⚠ gap — No output **derivation** documented — no field-level rule or formula, and therefore no lineage from `data/input/` (source: context/README.md § `data/output/`)
- [ ] ⚠ gap — No output **quality guarantees** documented (accuracy targets, reconciliation checks against inputs, tolerances), so no reconciliation check can be run (source: context/README.md § `data/output/`)
- [ ] ⚠ gap — No output **versioning/compatibility** rule documented (how schema changes are communicated, how consumers are protected) (source: context/README.md § `data/output/`)
- [ ] ⚠ gap — No output **consumer** documented (who or what reads this, and the decision it drives) (source: context/README.md § `data/output/`)
- [ ] ⚠ gap — No output **format & destination** documented (file type, API shape, table, dashboard, export target) (source: context/README.md § `data/output/`)
- [ ] ⚠ gap — No output **cadence & SLA** documented (when it must be available, freshness guarantee, what happens when it is late) (source: context/README.md § `data/output/`)
- [ ] ⚠ gap — No output **aggregation & grain** documented (what one row represents after transformation) (source: context/README.md § `data/output/`)
- [ ] ⚠ gap — No output **known limitations** documented (where the output is approximate, biased, or not fit for a given purpose) (source: context/README.md § `data/output/`)
- [ ] ⚠ gap — No output **sample** excerpt documented, so delivered output cannot be compared against a documented expectation (source: context/README.md § `data/output/`)

## Lineage (output field → input field or constant)

- [ ] ⚠ gap — Traceability cannot be established in either direction: with both `data/input/` and `data/output/` empty, there is no output field to trace and no input field or documented constant to trace it to (source: context/README.md § `data/output/` — Derivation)
- [ ] ⚠ gap — No dataset is documented in both directions, so the README's "if a dataset both arrives and is emitted, document it in both places" rule cannot be verified for any dataset (source: context/README.md § `data/`)

## Gaps

### Completeness-check cross-check (`context/README.md` § Completeness check)

- [ ] ⚠ gap — Unsatisfied: "Every input dataset has a document in `data/input/` with a full schema" — folder is empty (source: context/README.md § Completeness check)
- [ ] ⚠ gap — Unsatisfied: "Every output dataset has a document in `data/output/` with a full schema and field-level derivation" — folder is empty (source: context/README.md § Completeness check)
- [ ] ⚠ gap — Unsatisfied: "Every output field traces back to at least one input field or a documented constant" — no fields documented on either side (source: context/README.md § Completeness check)
- [ ] ⚠ gap — Unsatisfied: "Every document has front matter with an owner and a date" — no dataset documents exist, so no owner, last-updated date, or status (`draft` / `reviewed` / `authoritative`) can be recorded (source: context/README.md § Completeness check, § Rules that apply to every document)
- [ ] ⚠ gap — Unverifiable: "Sensitive fields are flagged, and no document contains live credentials or unmasked personal data" — no dataset documents exist to flag fields in or to inspect (source: context/README.md § Completeness check)

### Undocumented existing implementation

- [ ] ⚠ gap — The repository contains a `helios_forecast/` Python package with reader, validation, and aggregation modules that clearly consume and emit data, but no `data/input/` or `data/output/` document describes those datasets. The datasets it actually reads and writes must be documented before any field, validation rule, or derivation can be checked (source: repository working tree vs. empty `context/data/input/` and `context/data/output/`)

---

**Summary: 30 items, 30 gaps.**
