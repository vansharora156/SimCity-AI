# AI CODING PROMPTS — SAFE, SMALL IMPLEMENTATION UNITS

Copy a prompt into your coding assistant, replacing placeholders. Ask for tests with every implementation and review generated code before trusting numerical results.

## Prompt 01: synthetic city
> Create a Python module for a 6x6 synthetic city as WGS84 GeoJSON, with 36 zone IDs, residential/commercial/industrial types, housing unit capacities, job capacity, and initial modeled rent. Use a deterministic seed. Include schema validation and pytest tests. Do not use a real city or fabricate observed statistics.

## Prompt 02: geospatial validation
> Build a GeoPandas preprocessing module that validates CRS, polygon geometry, unique IDs, spatial joins and metric-area operations in an appropriate projected CRS. Return GeoJSON EPSG:4326. Add edge-case tests for invalid geometry and boundary ties. Do not silently assume degrees are meters.

## Prompt 03: Mesa households
> Implement a Mesa stable-3.x household ABM with deterministic seed, household budget, home/work zones, annual migration search and capacity constraints. Define policy-free baseline first. Add tests for same-seed reproducibility and housing occupancy invariants. Record exactly year 0..10 aggregates. Avoid LLM calls per agent.

## Prompt 04: rezoning counterfactual
> Add a zoning policy that changes housing supply after effective_year + construction_lag. Run matched baseline and policy scenarios from identical initial state/seed. Test no-op policy equality and zero pre-policy impact. Export paired metrics with units and model version.

## Prompt 05: API worker
> Implement FastAPI endpoints POST /api/v1/runs, GET /api/v1/runs/{id}, GET /api/v1/runs/{id}/results. Do not run CPU-heavy Mesa simulation in the HTTP request process. Validate Pydantic inputs; use a separate worker and bounded queues. Include integration tests and mocked output.

## Prompt 06: MapLibre UI
> Build a React TypeScript map editor using MapLibre and Terra Draw. Load GeoJSON zones, draw a polygon, pick land-use type and submit a versioned change to the backend. Provide loading/error/undo states and keyboard accessible controls. Credit data and tile providers.

## Prompt 07: dashboard
> Implement 4 time-series charts for population, modeled median rent, mean commute, and cost burden. Plot paired baseline vs intervention across year 0..10, with correct units, scenario provenance, uncertainty bands and “illustrative” labeling. Add a year slider tied to zone coloring.

## Prompt 08: validation
> Create pytest and experiment scripts for model invariants, reproducibility, no-op controls, policy lags, and paired 10-seed sensitivity summaries. Output a Markdown results report with actual test command, observed values and explicit missing validation evidence. Never invent experimental findings.

## Code review checklist
- Explicit schema/type of every variable, data unit and CRS
- Determinism, validation and runtime behavior
- Tests demonstrate mechanisms rather than mock all behavior
- No sensitive user records, no hidden paid dependencies
- Accurate attribution and no numeric claims beyond evidence
