# Revised research workflow — 22 December 2026

Freeze available source data, deterministic event treatment, fixed strategy parameters and reporting rules before each run. Run the unchanged baseline across the entire frozen label list with bounded workers. Preserve exclusions and uncertainties per stock; report actual model results before considering extensions.

```mermaid
flowchart TD
 A[Freeze available data, code and fixed rules] --> B[Build all stock inputs in parallel]
 B --> C[Quarantine invalid bars; split unsupported event boundaries]
 C --> D[Run fixed baseline: costs and complete intrabar paths]
 D --> E[Replay accounting and publish actual results plus limitations]
 E --> F[Preregister one regime hypothesis]
 F --> G[Compare without parameter search]
 G --> H[Robustness, shared-capital portfolio and dependence-aware inference]
 H --> I[Prospective observation]
```

Unknown primary evidence remains unknown. It does not prevent explicitly exploratory calculations. Source defects affecting economic interpretation trigger targeted corrections or sensitivity reports; they do not launch another universal archival clearance prerequisite. Unsupported boundaries create independent flat-start episodes; their equity curves are never stitched into a causal account.

The final first universe report is [here](../outputs/exploratory-universe-20261222-v3/REPORT.md). All inputs, every attempted label, per-stock ledgers and summary CSVs are retained. Original strict-admission research remains a separate certification track.
