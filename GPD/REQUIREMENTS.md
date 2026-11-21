# REQUIREMENTS — Scope and acceptance criteria

## Priorities
**P0** is required for demo; **P1** after P0; **P2** stretch only.

| ID | Priority | Requirement | Acceptance check |
|---|---|---|---|
| R01 | P0 | Study area loads | Synthetic GeoJSON appears on map with correct CRS |
| R02 | P0 | Draw a valid polygon | Polygon save returns a versioned scenario with unique ID |
| R03 | P0 | Edit zone residential capacity | Edited cells change after geometry intersection rules |
| R04 | P0 | Household ABM | 200/1,000 households have coherent, documented attributes |
| R05 | P0 | Housing search | No household occupies nonexistent housing; units cannot overfill |
| R06 | P0 | Annual timeline | Exactly 11 snapshots, year 0 through 10 |
| R07 | P0 | Baseline comparison | Baseline and changed run use matched seeds, same initial state |
| R08 | P0 | Scenario result API | Returns run ID, status, metadata, metric series and spatial changes |
| R09 | P0 | Map + charts | User can compare both scenarios and move year slider |
| R10 | P0 | Reproducibility | Same seed, inputs, versions give matching outputs |
| R11 | P0 | Model evaluation | At least unit tests, invariants and multi-seed sensitivity checks |
| R12 | P0 | Transparent labeling | Every simulated metric says modeled/scenario estimate |
| R13 | P1 | Transport improvement | Change in specified connections reduces generalized travel cost |
| R14 | P1 | Business/job dynamics | Simple job supply/demand adjustment and moves |
| R15 | P1 | Real map integration | One small study area import with verified provenance |
| R16 | P1 | Spatial database | Persist prepared zones, runs, policy geometries in PostGIS |
| R17 | P1 | Export bundle | CSV metrics + GeoJSON changes + manifest of assumptions |
| R18 | P1 | Scalability | Profile 1,000–5,000 agents; state time and memory targets as tested |
| R19 | P2 | Scenario sharing | Read-only shareable scenario link with permissions |
| R20 | P2 | Advanced calibration | Holdout-based calibration and uncertainty decomposition |

## Agent fields — minimum
`agent_id` (synthetic), `household_size`, `income_yearly`, `housing_budget_monthly`, `home_zone_id`, `work_zone_id`, `employed`, `tenure`, `mobility_preference`, `rng_stream`.

## Scenario fields — minimum
`scenario_id`, `name`, `base_dataset_id`, `seed`, `start_year`, `horizon_years=10`, `policy_changes[]`, `parameters`, `model_version`, `created_at`.

## Non-functional requirements
- Input validations: valid GeoJSON geometry, bounded coordinate ranges, limited polygon size, supported zone codes, policy year 0–10, agent count quotas.
- Performance: report measured performance; interactive run status; no blocking of normal API requests.
- Reliability: error messages, cancel/retry, idempotent run submission (if practical), no partial/corrupt output.
- Privacy: do not include real resident location/address, income or individual travel profiles.
- Security: CORS allowlist; no raw SQL string interpolation; job quotas and timeouts; no open admin endpoints.
- Licensing: acknowledge OSM contributor data and tile provider attribution; verify each external dataset license.
- Testing: pytest invariants & reproducibility; integration tests of edit/run/result endpoints; frontend smoke test.
- Accessibility: keyboard navigable panels; contrast; labels and tooltips; map controls accessible.

## Definition of Done for an individual feature
Code merged with tests passing; assumptions and limitations documented; API schema updated; no unexplained metric or negative unit values; result reviewed through the UI.
