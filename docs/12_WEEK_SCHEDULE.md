# 12-WEEK EXECUTION CALENDAR

**Assumption:** one student or small team, ~10–15 focused hours/week, with a synthetic MVP as the priority. Adapt duration as needed; dependencies matter more than dates.

| Week | Focus | Concrete outcome | Demo/checkpoint |
|---|---|---|---|
| 1 | Requirements and synthetic fixtures | Zones, parameters, agents schema | Validate sample GeoJSON and scope |
| 2 | GeoPandas + roads + CRS | Prepared zone files and graphs | Area/CRS test |
| 3 | Mesa agents | Household initialization, step order | 200 households, seed repeat |
| 4 | Housing dynamics + metrics | 10-year simulation CSV | 1,000 agents, invariants |
| 5 | Scenario engine | Rezoning, capacity and paired baseline | Policy effect after lag |
| 6 | FastAPI + worker | API and job lifecycle | Curl/OpenAPI end-to-end |
| 7 | React map editor | Draw valid zoning polygon | Edit persists across API |
| 8 | D3 charts, slider, compare | Full browser vertical slice | Synthetic user flow |
| 9 | Transit policy + audits | Travel-cost scenario | Controlled known-effect test |
| 10 | Seeds, sensitivity, real-data pilot | Uncertainty report | 10–30 paired runs |
| 11 | Hardening and deployment | CI, containers, run guide | Fresh start reproducible |
| 12 | Evaluation and presentation | Report, screenshots and demo | Complete checklist, honesty notes |

## Weekly ritual
**Monday:** pick 3–5 tasks from sprint backlog.  
**Midweek:** validate one vertical slice with an automated test.  
**Weekend:** record evidence in `GPD/STATE.md`, log changes and show a reproducible demo.

## Critical MVP path
Do not let unverified pricing data delay development. Keep synthetic city as reproducibility control even after adding real geography.

## Student demo done criterion
In 5 minutes: open a city, draw an industrial-to-residential zone edit, run the ten-year model, explain the capacity/relocation mechanism, compare matched baseline metrics and clearly state assumptions and uncertainty.
