# FASTAPI CONTRACT — Proposed v1 endpoints

Base path: `/api/v1`. Every response uses documented units, schema versions and error envelope. JSON snippets are illustrative **specifications**, not a running service.

| Method | Path | Purpose |
|---|---|---|
| GET | `/datasets` | List prepared datasets |
| GET | `/datasets/{id}/zones` | Return GeoJSON feature collection |
| POST | `/scenarios` | Create draft scenario |
| GET | `/scenarios/{id}` | Get draft/policies |
| POST | `/scenarios/{id}/changes` | Add zoning/transport policy |
| POST | `/runs` | Submit baseline/policy pair as worker job |
| GET | `/runs/{id}` | Status + progress + errors |
| GET | `/runs/{id}/results` | Yearly metrics, deltas, source manifest |
| GET | `/runs/{id}/zones?year=5` | Spatial outputs for slider |
| GET | `/health` | Service ready |

## Policy edit example
```json
{
  "scenario_id": "<uuid>",
  "policy_type": "rezone",
  "effective_year": 2,
  "construction_lag_years": 1,
  "attributes": {"new_land_use": "residential", "additional_housing_units": 120},
  "geometry": {
    "type": "Polygon",
    "coordinates": [[[75.8,30.9],[75.81,30.9],[75.81,30.91],[75.8,30.9]]]
  }
}
```

**Important:** coordinates above are a purely illustrative geometry; they do **not** identify the chosen project area.

## Run submission
```json
{
  "scenario_id": "<uuid>",
  "mode": "paired_comparison",
  "seeds": [42, 43, 44],
  "horizon_years": 10,
  "agent_count": 1000
}
```

Return `202 Accepted`:
```json
{"job_id":"<uuid>","status":"queued","status_url":"/api/v1/runs/<uuid>"}
```

## Result shape
```json
{
  "job_id": "<uuid>",
  "status": "completed",
  "metadata": {"model_version":"v0.1","data_version":"synthetic-v1","seeds":[42,43,44],"empirically_calibrated":false},
  "units": {"median_rent_monthly":"INR/month", "mean_commute_min":"minutes"},
  "years": [
    {"year":0,"baseline":{"population":2500},"policy":{"population":2500},"delta":{"population":0}}
  ],
  "warnings": ["Illustrative synthetic simulation; not a validated forecast"]
}
```

## Validation and errors
- `400` for unsupported policy; `404` for unknown dataset/scenario; `409` for duplicate/conflicting run state; `422` for invalid polygon/years/parameters; `429` quota; `500` sanitized server error.
- Bound scenario feature counts, polygons, agent counts and simulation years; allow CORS only from configured frontend origins.
- Avoid exposing raw error tracebacks or dataset paths in API responses.
- If results are large, provide paged/aggregated metrics and file export instead of shipping all agent state.
