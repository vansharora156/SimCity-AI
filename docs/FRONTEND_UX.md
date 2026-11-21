# FRONTEND UX — REACT + MAPLIBRE + TERRA DRAW + D3

## Screen layout

```text
┌────────────────────── top: city, scenario, baseline, help ────────────────────┐
│ Left panel (policy form) │ Center map/zone layers │ Right panel (KPI cards)  │
│ draw / edit / undo      │ zoning + transit layer │ population, rent, time   │
│ land use + policy year  │ highlighted change     │ affordability pressure  │
├───────────────────────────────────────────────────────────────────────────────┤
│ Year slider 0..10 + run status + baseline/policy comparison charts           │
└───────────────────────────────────────────────────────────────────────────────┘
```

## Main components
- `CityMap`: MapLibre instance with selectable layers.
- `ZoningEditor`: Terra Draw polygon controls, undo, editing and validation.
- `PolicyPanel`: land-use type, capacity impact, effective year, assumptions.
- `ScenarioRunner`: simulate, cancel (if supported), progress, retry.
- `YearTimeline`: slider 0..10, keyboard support, timestamp labels.
- `KpiComparison`: four metrics, baseline/policy/delta and correct units.
- `ZoneInspector`: click zone to see simulated yearly changes and data confidence.
- `AssumptionPanel`: parameters, seed counts, data provenance and limits.
- `ExportMenu`: CSV + GeoJSON + model/data/scenario version metadata.

## State management
Store scenario draft and policy geometries separately from immutable simulation results; warn on unsaved changes. Cache by `scenario hash + model version + data version`. Year slider selects an output snapshot; it should **not** rerun the simulation.

## Interaction flow
1. Load synthetic/real study area with source warning.
2. User picks `Residential` and draws a policy polygon.
3. Show affected zones and capacity estimate, ask user to confirm policy options.
4. Submit scenario + run pair; show queued/running/failed/complete.
5. Once complete, plot metric lines and allow year slider/map inspection.
6. Enable download and a visible **Illustrative / calibrated** result badge in the information panel (not a claim of accuracy).

## Acceptance criteria
- Map polygons use correct longitude/latitude order and render in expected location.
- Invalid edit remains editable and shows error, not a broken map.
- Complete keyboard support for forms and timeline controls.
- Charts name units and source / model version, display uncertainty when available.
- Mobile fallback stacks panels; desktop prioritized for demonstration.
- Credit OSM and any tile provider; respect each provider's usage policy.

## Useful sources
- MapLibre: https://maplibre.org/maplibre-gl-js/docs/
- Terra Draw example: https://maplibre.org/maplibre-gl-js/docs/examples/draw-geometries-with-terra-draw/
- D3: https://d3js.org/
