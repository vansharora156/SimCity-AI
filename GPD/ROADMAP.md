# ROADMAP — 12-week milestone plan

## Milestone v0.1: Credible synthetic end-to-end MVP (Weeks 1–8)

| Phase | Week(s) | Focus | Must-pass gate |
|---|---|---|---|
| 01 | 1 | Scope, synthetic data, metric contract | Project/requirements signed off; synthetic sample valid |
| 02 | 2 | Geospatial preparation | Valid CRS, cells and roads; area tests pass |
| 03 | 3–4 | ABM baseline + housing market | Mesa runs 10 years, invariants pass, seed repeatable |
| 04 | 5 | Scenario/policy engine | Rezoning changes capacity, baseline comparison works |
| 05 | 6 | FastAPI + worker | Submit/status/result API without blocking |
| 06 | 7–8 | React + map + charts | Draw, simulate, compare, export in browser |

## Milestone v0.2: Explainable evaluation and real-data pilot (Weeks 9–12)

| Phase | Week(s) | Focus | Must-pass gate |
|---|---|---|---|
| 07 | 9–10 | Transit, runs, sensitivity + optional real study area | Model report, uncertain outcomes labeled |
| 08 | 11–12 | Testing, deployment, demo, report | Reproducible demo and limitations walkthrough |

## Critical dependency order
`synthetic zone definitions → coherent agents → housing capacity rules → deterministic model → scenario engine → API worker → map editor → baseline compare → uncertainty → empirical calibration`.

Avoid collecting huge OSM datasets or building a beautiful dashboard before one baseline policy actually causes a measurable change.

## Exit criteria
- **End W2:** `data/processed/zones.geojson` (or documented generated alternative), correct CRS and data dictionary.
- **End W4:** CLI outputs yearly CSV for 1,000 agents, invariants pass.
- **End W5:** one test demonstrates `residential rezoning → additional units → possible change in household distribution`.
- **End W6:** FastAPI scenario run is asynchronous to HTTP request and status can be polled.
- **End W8:** integrated web demo with year slider + baseline compare.
- **End W10:** 10-seed baseline/policy paired comparison with uncertainty band and documented limitations.
- **End W12:** deployed demo, README, tests, presentation and reproducible example.

## Scope control
If behind schedule, cut **business openings**, live routing and real-map calibration first. Preserve deterministic synthetic ABM, one functioning zone policy, metrics, validation, and UI.

## Links
Each phase has its own `GPD/phases/<phase>/NN-01-PLAN.md` with tasks, dependencies, checks and outputs. See `../docs/12_WEEK_SCHEDULE.md`.
