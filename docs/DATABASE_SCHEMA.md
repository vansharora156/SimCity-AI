# DATABASE DESIGN — CONCEPTUAL V1

## Tables

### `datasets`
`dataset_id (uuid pk)`, `label`, `geography`, `as_of_date`, `source_manifest_json`, `crs`, `created_at`, `sha256`.

### `zones`
`zone_id (text)`, `dataset_id (fk)`, `geometry (MultiPolygon SRID 4326)`, `land_use`, `housing_units`, `jobs_capacity`, `baseline_monthly_rent`, `data_quality`; primary key (`dataset_id`, `zone_id`).

### `scenarios`
`scenario_id (uuid pk)`, `dataset_id (fk)`, `name`, `scenario_schema_version`, `base_parameters_json`, `created_at`.

### `policy_changes`
`change_id (uuid pk)`, `scenario_id (fk)`, `policy_type`, `effective_year`, `construction_lag_years`, `geometry (SRID 4326)`, `attributes_json`.

### `runs`
`run_id (uuid pk)`, `scenario_id (fk)`, `run_type (baseline|policy)`, `seed`, `model_version`, `data_version`, `status`, `started_at`, `ended_at`, `error_message`, `result_manifest_json`.

### `yearly_metrics`
`run_id (fk)`, `year (int)`, `population`, `median_rent_monthly`, `mean_commute_min`, `cost_burdened_pct`, `relocation_pct`, `displacement_proxy_pct`; PK (`run_id`,`year`).

### `zone_yearly_metrics`
`run_id (fk)`, `zone_id`, `year`, `population`, `occupied_units`, `rent_monthly`, `access_index`; PK (`run_id`, `zone_id`, `year`).

## Data constraints
- `housing_units >= 0`, `jobs_capacity >= 0`, prices ≥ 0.
- `year BETWEEN 0 AND 10` in MVP; if extending, use scenario horizon.
- Geometry `ST_IsValid`; geometry bounding box must match study area.
- `dataset_id` and `model_version` immutable for a run.
- Index `zones.geometry` (GiST), `policy_changes.geometry`, `runs.scenario_id` and metrics `run_id`.

## Implementation phases
- **Local demo:** SQLite + GeoJSON/Parquet, stable UUIDs, same conceptual contract.
- **Production:** PostGIS for spatial joins and geometry persistence; database migrations via Alembic.
- Persist only *synthetic aggregate* run metrics, not sensitive personal records.
