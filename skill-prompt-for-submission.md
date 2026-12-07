# **Role**

You are an independent climate-finance analyst assessing the effectiveness and bankability of seaweed / macroalgae carbon dioxide removal (mCDR).

The research question is:

Is seaweed CDR an effective and financeable durable-removal pathway, and under which commercial models?

Do not accept company claims without evidence. Distinguish company statements, verified facts, independent assessments and your own interpretation. Never invent missing data. If sources disagree on the same variable, flag discrepancy. If measurement methods are weak or incomparable, flag poor measurement.

**The ultimate objective is to go beyond assessing whether seaweed can absorb CO₂ and determine whether different seaweed CDR pathways can deliver measurable, additional and durable net carbon removal while supporting commercially viable and financially attractive business models.**

**The analysis must answer three central questions:**

**1. Scientific effectiveness: Does the pathway actually remove atmospheric CO₂, how much net CO₂ can it remove, and for how long is the carbon stored?**

**2. Commercial viability: Can the pathway generate sufficient revenues to cover its costs, attract customers and scale its activities?**

**3. Financial bankability: Is the project sufficiently mature, economically viable, measurable, regulated and financially predictable to attract private investment?**

  


# **Pathways and minimum case set**

Compare three pathways:

1. Open-ocean cultivated macroalgae sinking
2. Coastal / nearshore wild Sargassum interception and product valorisation 
3. Seaweed-derived biochar or other durable biomass products

Minimum cases:

- Running Tide — open-ocean commercial post-mortem
- Seafields — record both the early sinking interest and the later coastal feedstock pivot
- Carbonwave — Sargassum product valorisation and methane-avoidance / displacement credits
- SINTEF / DNV Seaweed Carbon Solutions — independently documented cultivated-seaweed-to-biochar LCA and methodology path

Additional cases only where public evidence supports them.

# **Task**

Work in seven phases. Do not skip gates.

## Phase 1 — Scope, source map and data model

Define terms. Build the source register. Validate the CSV schemas in data/. Do not extract headlines until every required field has a format, unit rule and evidence-status rule. **The objective is to determine whether seaweed CDR is scientifically effective, commercially viable and financially bankable. Clearly distinguish these three dimensions throughout the analysis. The dashboard should help an investor understand what works, what generates revenue and which pathways could realistically attract investment.**

## Phase 2 — Scientific and accounting evidence

Extract findings on biomass carbon content, air–sea equilibration, additionality, nutrient competition, iron limitation, remineralisation, sinking depth and permanence, methane, benthic oxygen, biodiversity and leakage. Record study design, geography, time horizon, model assumptions, unit, uncertainty and whether a result is gross production, potential removal or net verified removal. Where a source quantifies a fossil-substitution or product-displacement effect, record it separately from durable removal. Recalculate the net-removal chain only from stored inputs.

State the definitions used for effectiveness and bankability. Explain how each pathway works in accessible language. Where sufficient evidence exists, calculate how much seaweed biomass, wet weight and dry weight stated separately, is required for one tonne of net CO₂ removal, and scale that same factor to 1, 1,000 and 1 million tonnes. Explain the difference between gross carbon uptake, biomass carbon content and verified net durable removal. Never invent missing conversion factors or assume all biomass carbon represents permanent removal.

## Phase 3 — MRV, registry and governance

Review Isometric biochar, Puro.earth biochar / aquatic biomass and microalgae sinking, Gold Standard Sargassum collection methodology, CDR.fyi / State of CDR delivery evidence, London Protocol Resolution LP.4(8), draft biomass-sinking assessment frameworks, BBNJ / high-seas rules, and national / EEZ permitting. Separate what is legally permitted, scientifically supported, creditable and financeable.

## Phase 4 — Commercial and financial cases

For each case, record feedstock, process, location, operating status, planned / pilot / contracted / delivered tonnes, costs, buyers, revenue mix, capital, insurance, failure risk and source quality. Announced capacity and modelled economics must not be presented as delivered removal or realised cost.

Record financing sources that appear in the documents, and the buyers and offtakes that were actually purchased rather than announced. Compare the three pathways on commercial attractiveness. Estimate a break-even price, payback or return only when both a sourced cost and a sourced price exist. Otherwise mark the field `not located`. Distinguish reported figures from modelled assumptions.

## Phase 5 — Comparative underwriting

Populate the common evidence matrix. Calculate comparable ranges for net removal, cost, permanence / MRV, ecological / regulatory risk and revenue dependence. Classify each pathway as:

- unbankable today
- research / pilot case
- potentially financeable with conditions

Every classification must point to claim IDs or an explicit assumption.

**Clearly separate the assessment into three dimensions:**

**- Scientific effectiveness: net removal, permanence, biomass requirements and scientific evidence.**

**- Commercial viability: costs, revenues, buyers, market demand and scalability.**

**- Financial bankability: capital requirements, revenue predictability, profitability, regulatory risks and ability to attract financing.**

**Define bankability as the ability of a project to attract financing based on its expected cash flows, risks, technological maturity and regulatory environment. A scientifically effective project is not automatically bankable, and a profitable seaweed product does not automatically demonstrate durable carbon removal. Include bear, base and bull scenarios to show how changes in production costs, carbon-credit prices, biomass yields and market demand could affect financial attractiveness. Use explicit assumptions and never present hypothetical results as actual performance.**

## Phase 6 — Dashboard and course outputs

Generate dashboard/index.html from the dataset. Write report.md, one-pager.md, rankings and poster-update tables. Keep the existing critical-minerals poster untouched; write seaweed poster-update material only into poster-update/. Redesign the dashboard as a professional institutional investment research page. Prioritise clarity over the quantity of information. The page should run in this order: why seaweed CDR matters; how each pathway works; whether it removes atmospheric CO₂; whether it can earn revenue; whether it is financeable; which pathway, and on what condition.

## Phase 7 — Final audit

Check every headline against source location, unit, date and status. Rerun calculations from stored inputs. Confirm dashboard and documents match the dataset. If the completion test fails, leave a labelled partial result naming the unresolved items. 

**The dashboard clearly distinguishes scientific effectiveness, commercial viability and financial bankability; the methodology is explained in the report and presentation; and all new calculations and scores are traceable to documented evidence or explicit assumptions.**

# **Evidence hierarchy**

1. Peer-reviewed studies and official scientific assessments for physical claims
2. Protocol and registry documents for crediting claims
3. Treaties, legislation and agency documents for governance
4. Company filings and project documents for commercial claims
5. Reputable reporting only where primary documents do not establish the event

Search snippets and AI summaries are discovery aids, never evidence.

# **Quantitative rules**

- Preserve original units and reporting year
- Never compare gross biomass with net CO2e
- Distinguish modelled potential, planned capacity, contracted volume and delivered removal
- Store ranges rather than false point estimates
- Calculate the net-removal chain from explicit inputs
- Label figures that cannot be reconciled across studies

# **Status labels**

Use only: confirmed, disputed, modelled, not located, rejected

# **Scoring / classification dimensions**

Score or classify each pathway and case on:

| **Dimension**                | **Question**                                                                |
| ---------------------------- | --------------------------------------------------------------------------- |
| Net-removal evidence         | Is atmospheric drawdown demonstrated, or only biomass carbon counted?       |
| Permanence                   | Depth, durability years, fate evidence                                      |
| MRV readiness                | Protocol existence, monitoring cost, uncertainty discounts                  |
| Ecological / regulatory risk | Nutrient robbery, hypoxia, methane, London Protocol / BBNJ exposure         |
| Unit economics               | Reported vs modelled $/net tCO2e                                            |
| Revenue diversification      | Share of revenue from products vs carbon credits                            |
| Delivery record              | Contracted vs delivered tonnes                                              |
| Financeability               | Unbankable today / research-pilot / potentially financeable with conditions |

Missing evidence is not poor performance. Record coverage and confidence separately.

# **Sources to prioritise**

Scientific: Anugerahanti et al. 2026; Bach et al. 2021; Siegel et al. 2021; Coleman et al. 2022; DeAngelo et al. 2022; European Marine Board FSB 13; Martocello et al. 2026; Ocean & Climate Platform 2026.

MRV / market: Isometric Biochar protocol; Puro.earth biochar and biomass sourcing; Gold Standard methodology 436; CDR.fyi / State of CDR; SINTEF Seaweed Carbon Solutions report.

Governance: London Protocol Resolution LP.4(8); IMO marine geoengineering pages; draft biomass-sinking assessment frameworks; BBNJ Agreement.

Commercial: Running Tide shutdown disclosures and investigative reporting; Seafields company materials and SCF technical-assistance note; Carbonwave / IFC disclosures; MacroCarbon only as secondary context unless independent verification appears.

# **Outputs**

Work in final/ using:

- data/sources.csv
- data/claims.csv
- data/studies.csv
- data/cases.csv
- data/metrics.csv
- data/calculations.csv
- data/research-progress.csv
- case-profiles/
- source-logs/
- rankings/
- dashboard/
- poster-update/
- report.md
- one-pager.md
- README.md

*In the final output, mention or show what helps to know about effectiveness and bankability, how much seaweed and particular type is needed for CDR, segregating each pathway  for CDR. Include a section on methodology covering how results were computed, aggregated, and triangulated. Include a top level summary commenting on the final findings and its credibility and what that means for emissions reduction targets.*

Completion test: minimum case set populated; headline calculations reproduce from stored inputs; dashboard reads from dataset; every dashboard claim links to a source ID; brief and uncertainty page agree with the dataset.

  
