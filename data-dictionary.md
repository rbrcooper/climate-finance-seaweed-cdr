# Data dictionary

All quantitative fields carry `source_id`, `value_year`, `unit`, `scope`, `status` and `confidence` either on the same row or via a linked claim ID.

## Status

| Value | Meaning |
|---|---|
| confirmed | Extracted from an opened primary or independent source |
| disputed | Sources disagree on the same object |
| modelled | Model / TEA / simulation result, not a measured delivery |
| not located | Searched; no usable figure found |
| rejected | Claim checked and discarded |

## Confidence

`high` | `medium` | `low`

High requires a primary document opened for that claim. Medium allows a reputable secondary report that quotes a primary figure with enough context. Low is a company claim or an incomplete extract.

## Files

### `data/sources.csv`

| Field | Rule |
|---|---|
| source_id | Unique ID, e.g. SRC001 |
| organisation_or_author | Named author or institution |
| title | Full title |
| publication_date | ISO date or year-month if day unknown |
| document_type | peer_reviewed / protocol / treaty / company / journalism / institutional |
| url | Canonical URL |
| accessed_date | ISO date the source was opened |
| read_status | `full_text` if a file in `source-logs/fulltext/` was opened and a passage quoted in `source-logs/re-read-2026-12-07.md`; otherwise `not_re_read` |
| notes | Scope limits, paywall, PDF vs HTML |

### `data/claims.csv`

| Field | Rule |
|---|---|
| claim_id | Unique ID |
| pathway_or_case | pathway code, case_id, or `cross_cutting` |
| topic | science / mrv / governance / commercial / cost / ecology / finance |
| claim_text | Atomic claim |
| value_low | Numeric low bound if applicable |
| value_high | Numeric high bound if applicable |
| value_point | Point estimate if no range |
| unit | Exact unit string |
| value_year | Year the figure refers to |
| scope | Geography / scenario / object measured |
| status | confirmed / disputed / modelled / not located / rejected |
| confidence | high / medium / low |
| source_id | Link to sources.csv |
| source_location | Page, section, figure or paragraph |
| measurement_object | gross_biomass / potential_removal / net_atmospheric / contracted / delivered / cost_modelled / cost_reported / other |
| notes | Discrepancies and caveats |

### `data/studies.csv`

Study-level metadata for scientific papers and institutional assessments.

### `data/cases.csv`

One row per commercial / project case with classification fields and linked claim IDs.

### `data/metrics.csv`

Derived comparative metrics used by the dashboard and poster pack. Must cite claim IDs.

### `data/calculations.csv`

Stored inputs and outputs for the net-removal chain and cost checks. Must be reproducible by `scripts/validate_calculations.py`.

### `data/research-progress.csv`

Phase completion tracker.
