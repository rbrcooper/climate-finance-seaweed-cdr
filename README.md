# Seaweed CDR due diligence (`final/`)

Research-first AI agent workspace for assessing whether seaweed / macroalgae carbon dioxide removal is scientifically effective, commercially viable and financially bankable, and what that implies for land-based drawdown / overshoot portfolios.

## Open these first

| File | What it is |
|---|---|
| [agent-prompt.md](agent-prompt.md) | Short Cursor agent description |
| [skill-prompt-for-submission.md](skill-prompt-for-submission.md) | Full operating procedure |
| [report.md](report.md) | Research brief |
| [one-pager.md](one-pager.md) | Challenges, verification, uncertainties |
| [dashboard/index.html](dashboard/index.html) | Tabbed institutional research page |
| [data-dictionary.md](data-dictionary.md) | Schema and status rules |
| [poster-update/](poster-update/) | Poster-ready metrics and copy (does not overwrite `poster/`) |

## Dashboard tabs

1. **Brief** — research question, executive summary, land-based drawdown framing  
2. **Pathways** — mechanics, three-dimension cards, evidence matrix, investment view  
3. **Cases** — minimum case set (revenue, financing, insurance, failure), cost scenarios, charts  
4. **Scale & targets** — drawdown booking matrix, GtCO₂ comparator, biomass scaling  
5. **Science & MRV** — studies table, governance / BBNJ, registry boundaries  
6. **Evidence** — methodology, verification limits, searchable claim register  

## Pathways and cases

1. Open-ocean cultivated sinking — Running Tide post-mortem  
2. Coastal Sargassum valorisation — Seafields; Carbonwave  
3. Seaweed-to-biochar — SINTEF / DNV Seaweed Carbon Solutions  

## Rebuild

```text
py -3 final/scripts/validate_calculations.py
py -3 final/scripts/build_dashboard.py
```

## Update workflow

1. Add or edit rows in `data/sources.csv` and `data/claims.csv`.
2. Update `data/cases.csv`, `data/metrics.csv`, `data/studies.csv` and `data/calculations.csv` only from claim IDs.
3. Refresh case profiles / source logs.
4. Run validation, then rebuild the dashboard and poster-update tables.
5. Only then revise `report.md` / `one-pager.md` so prose tracks the dataset.

## Status labels

`confirmed` | `disputed` | `modelled` | `not located` | `rejected`
