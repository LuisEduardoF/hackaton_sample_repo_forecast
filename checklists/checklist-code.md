# Code Checklist

Generated from the `business/` and `product/` context documents. Do not hand-edit to close a gap — fix the source context doc and regenerate instead.

**Context inventory (context folder: `context/`)**

| Folder | Documents found |
| --- | --- |
| `business/` | none (empty — `.gitkeep` only) |
| `product/` | none (empty — `.gitkeep` only) |
| `data/input/` | none (empty — `.gitkeep` only) — see `checklist-data.md` |
| `data/output/` | none (empty — `.gitkeep` only) — see `checklist-data.md` |

Only `context/README.md` (the scaffold instructions) is present. No PDF, TXT, or XML context document exists, so **no functional requirement, business rule, acceptance criterion, non-functional requirement, interface, or business constraint can be derived**. Every item below is therefore a gap: something the context folder is expected to document and does not. Nothing has been inferred from the repository source code — the context docs are the source of truth.

## Functional requirements

- [ ] ⚠ gap — No functional requirements documented. `context/product/` is empty, so there is no numbered, testable `must` / `should` / `could` statement to build against. Expected in a `product/03-requirements.<pdf|txt|xml>` document (source: context/README.md § `product/`)

## Business rules & edge cases

- [ ] ⚠ gap — No business rules or edge cases documented. Expected in a `product/04-rules-and-edge-cases.<pdf|txt|xml>` document — "the logic that is not obvious from the happy path" (source: context/README.md § `product/`)

## Acceptance criteria

- [ ] ⚠ gap — No acceptance criteria documented, so no requirement can be proven met. Expected in a `product/05-acceptance-criteria.<pdf|txt|xml>` document (source: context/README.md § `product/`)

## Non-functional requirements

- [ ] ⚠ gap — No non-functional requirements documented (latency, throughput, availability, privacy, retention, localisation all unstated). Expected in the "Non-functional requirements" section of a `product/` document (source: context/README.md § `product/`)

## Interfaces & dependencies

- [ ] ⚠ gap — No interfaces documented (screens, APIs, integrations, notifications). Expected in the "Interfaces" section of a `product/` document (source: context/README.md § `product/`)
- [ ] ⚠ gap — No dependencies documented (teams, vendors, systems this relies on). Expected in the "Dependencies" section of a `product/` document (source: context/README.md § `product/`)
- [ ] ⚠ gap — No scope boundary documented (in scope / explicitly out of scope / deferred), so the code has no defined edge. Expected in a `product/01-scope-and-vision.<pdf|txt|xml>` document (source: context/README.md § `product/`)
- [ ] ⚠ gap — No users, personas, or user journeys documented (including unhappy paths), so no flow can be implemented or verified. Expected in a `product/02-personas-and-journeys.<pdf|txt|xml>` document (source: context/README.md § `product/`)

## Constraints (from business context)

- [ ] ⚠ gap — No constraints documented (budget, timeline, legal, regulatory, contractual, brand), so no implementation constraint can be carried into the code. Expected in a `business/05-constraints-and-risks.<pdf|txt|xml>` document (source: context/README.md § `business/`)
- [ ] ⚠ gap — No success metrics / KPIs, baselines, targets, or measurement windows documented, so nothing tells the implementation what to instrument or optimise. Expected in a `business/04-metrics-and-targets.<pdf|txt|xml>` document (source: context/README.md § `business/`)
- [ ] ⚠ gap — No risks and assumptions documented, so no assumption can be encoded as a guard or test. Expected in a `business/05-constraints-and-risks.<pdf|txt|xml>` document (source: context/README.md § `business/`)

## Gaps

### Empty context folders

- [ ] ⚠ gap — `context/business/` is empty (`.gitkeep` only). The commercial and organisational context — why this work exists and how success is judged — is entirely undocumented (source: context/README.md § Structure)
- [ ] ⚠ gap — `context/product/` is empty (`.gitkeep` only). The functional context — what is being built and how it must behave — is entirely undocumented (source: context/README.md § Structure)

### Missing `business/` documents (per the suggested set in `context/README.md`)

- [ ] ⚠ gap — Missing `business/01-problem-and-opportunity.<pdf|txt|xml>`: what is broken or missing today and the cost of leaving it that way (source: context/README.md § `business/`)
- [ ] ⚠ gap — Missing `business/02-market-and-customers.<pdf|txt|xml>`: segments, sizes, who pays, who uses, how they buy; plus business model / unit economics / pricing (source: context/README.md § `business/`)
- [ ] ⚠ gap — Missing `business/03-stakeholders.<pdf|txt|xml>`: decision makers, approvers, blockers, who must be kept informed (source: context/README.md § `business/`)
- [ ] ⚠ gap — Missing `business/04-metrics-and-targets.<pdf|txt|xml>`: KPIs moved, current baseline, target, measurement window (source: context/README.md § `business/`)
- [ ] ⚠ gap — Missing `business/05-constraints-and-risks.<pdf|txt|xml>`: constraints, risks, assumptions; also competition and alternatives, including "do nothing" and manual workarounds (source: context/README.md § `business/`)
- [ ] ⚠ gap — No glossary of internal vocabulary an outsider would misread, in any `business/` document (source: context/README.md § `business/`)

### Missing `product/` documents (per the suggested set in `context/README.md`)

- [ ] ⚠ gap — Missing `product/01-scope-and-vision.<pdf|txt|xml>` (source: context/README.md § `product/`)
- [ ] ⚠ gap — Missing `product/02-personas-and-journeys.<pdf|txt|xml>` (source: context/README.md § `product/`)
- [ ] ⚠ gap — Missing `product/03-requirements.<pdf|txt|xml>` (functional + non-functional) (source: context/README.md § `product/`)
- [ ] ⚠ gap — Missing `product/04-rules-and-edge-cases.<pdf|txt|xml>` (source: context/README.md § `product/`)
- [ ] ⚠ gap — Missing `product/05-acceptance-criteria.<pdf|txt|xml>` (source: context/README.md § `product/`)
- [ ] ⚠ gap — No "Open questions / not yet decided" record for outstanding product decisions and their owners, required at the end of every document (source: context/README.md § `product/`, § Rules that apply to every document)

### Completeness-check cross-check (`context/README.md` § Completeness check)

- [ ] ⚠ gap — Unsatisfied: "`business/` explains why the project exists and how success is measured" — folder is empty (source: context/README.md § Completeness check)
- [ ] ⚠ gap — Unsatisfied: "`product/` contains requirements specific enough to test against" — folder is empty (source: context/README.md § Completeness check)
- [ ] ⚠ gap — Unsatisfied: "Every document has front matter with an owner and a date" — no documents exist, so no title / owner / last-updated / status (`draft` / `reviewed` / `authoritative`) / summary can be recorded or carried forward as a caveat on any item (source: context/README.md § Completeness check, § Rules that apply to every document)

### Undocumented existing implementation

- [ ] ⚠ gap — The repository contains a `helios_forecast/` Python package (config, readers, validation, market, forecast, aggregate, pipeline, models, dates) with no corresponding `business/` or `product/` document describing what it must do or how it is judged. Its behaviour cannot be checked against any requirement until the context folder is filled in (source: repository working tree vs. empty `context/product/`)

---

**Summary: 29 items, 29 gaps.**
