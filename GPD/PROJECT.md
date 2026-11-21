# PROJECT — SimCity AI

## Vision
Build an interactive, explainable **urban zoning scenario simulator** so a planner or student can test hypothetical land-use and transit changes and see how heterogeneous households and businesses may react over simulated time.

## Problem statement
Static dashboards often show today’s indicators. They rarely make interdependent, explicit behavior assumptions for migration, housing scarcity, rent pressure and commuting after a zoning change. ABM can explore plausible outcomes and trade-offs, but **cannot establish an accurate forecast without local calibration and validation**.

## Research questions
1. How do residential capacity changes affect modeled rent, population density and relocation?
2. How does improved transit accessibility affect commuting and neighborhood attractiveness?
3. Under which assumptions do residents face increasing housing-cost burdens or displacement risk?
4. Which results are stable across seeds and reasonable parameter ranges?

## Primary user flow
1. Load a synthetic city or a prepared local study area.
2. Select baseline assumptions; inspect population, housing capacity and jobs.
3. Draw a zoning polygon or a proposed transport line.
4. Configure policy start year and key policy parameters.
5. Run baseline and intervention with **matched random seeds**.
6. Scrub from year 0 to year 10; view maps and four key metrics.
7. Export assumptions, data provenance, CSV time series and a limitations statement.

## Actors
- **Planner / researcher:** creates and compares scenarios.
- **Household agents:** choose to remain or move subject to income, rent and available housing.
- **Job/business locations:** affect job availability, housing demand and commuting destinations.
- **City environment:** zones, roads, travel costs, homes and affordability constraints.

## Minimum viable scope
- Study area: synthetic city of 20–50 cells or zones; optional one real **small-area** map once validated.
- Population: begin with 200 agents; tune to 1,000. Target 5,000 only after profiling.
- Simulation: annual ticks for 10 years; fixed initial seeded synthetic population.
- Policies: rezone to residential and add/improve a public transport corridor (abstract travel-cost adjustment).
- Outputs: zone population, median **modeled** rent, mean commute, housing cost burden, displacement/relocation proxy.
- Visualization: editor, run button, year slider, comparison charts, assumptions sidebar.

## Success at completion (MVP)
- [ ] A valid user-drawn polygon changes zoned housing capacity.
- [ ] Running the same scenario/version/seed produces the same year-by-year outputs.
- [ ] Housing units occupied never exceed modeled capacity.
- [ ] Baseline and intervention run with matched initial populations/seeds.
- [ ] Each output metric has a documented formula and a labeled unit.
- [ ] At least 10 seeds for a small experiment can be compared with error bands.
- [ ] A complete run returns results to React without freezing HTTP requests.
- [ ] Model validation report distinguishes synthetic demonstration from empirical evidence.
- [ ] Data license, attribution, provenance and scenario assumptions are visible.

## Non-goals / guardrails
Not a legal zoning authority, official land-use recommendation, real-time transportation model or a claim about actual displacement of named people. Do not use the simulator alone for decisions affecting residents. Exclude sensitive individual-level resident information; agents are synthetic abstractions.

## Constraints and definition of honest outputs
Use public/open data where possible. City-specific zoning polygons, housing prices and commuting may not be openly available or sufficiently recent. When missing, use documented assumptions and label the result **illustrative**. Never brand simulated 10-year curves as verified real-world predictions.
