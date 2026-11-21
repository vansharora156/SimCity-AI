# SYSTEM ARCHITECTURE

## High-level flow

```mermaid
flowchart TD
  UI[React + MapLibre/Terra Draw + D3] -->|GeoJSON zoning edit| API[FastAPI]
  API --> DB[(PostgreSQL/PostGIS)]
  API --> Q[(Redis queue)]
  Q --> WRK[Python simulation worker]
  WRK --> GEO[GeoPandas + OSMnx processing]
  WRK --> MESA[Mesa Model: households, jobs, housing market]
  WRK --> DB
  API -->|run status/results| UI
```

For local MVP, use SQLite + local file results and a single separate worker process before deploying Redis/PostGIS. Do not introduce every service before a working vertical slice.

## Logical boundaries
- `frontend/features/scenarios`: form state and policy change list; never compute the authoritative model.
- `frontend/map`: projection/rendering/drawing; send GeoJSON EPSG:4326.
- `backend/app/api`: validation, auth (if added), coordination, result serialization; avoid simulation CPU loops in request handlers.
- `backend/simulation`: Mesa model with injected parameters and deterministic randomness.
- `backend/spatial`: data acquisition/preprocessing; cache, provenance and CRS checks.
- `backend/app/workers`: asynchronous execution in separate process, failure capture, run timeouts and cancellation.
- `backend/data`: immutable versioned baseline datasets and results manifests.

## Reproducibility key
`run_fingerprint = hash(model_version, data_version, scenario_json_canonical, calibration_version, seed)`.
Ensure deterministic update order and avoid using global `random` or nondeterministic SQL ordering.

## Geospatial contracts
- API/drawings: **WGS84 EPSG:4326** (`[longitude, latitude]` GeoJSON coordinate order).
- Spatial processing: locally appropriate **projected metric CRS**, selected and recorded explicitly.
- Intersections: define boundary crossing semantics (e.g. zone centroid, area overlap threshold >= 50%).
- Geometry validity: detect/fix or reject invalid shapes and log repairs. Avoid silent changes.

## CPU-load approach
1. FastAPI responds with a `run_id` immediately.
2. Worker executes paired baseline and policy, logs percent completion.
3. Store year-by-year aggregate metrics, plus zone-level outputs.
4. Frontend polls or subscribes to status; never ties up synchronous request while simulation runs.
5. Implement quota and maximum horizon before public deployment.

## Deployment choice
Minimum: React static host + containerized FastAPI + separate worker + PostgreSQL/PostGIS + Redis. Use same immutable dataset files for every worker replica. Protect scenario data and prohibit arbitrary code execution through user inputs.
