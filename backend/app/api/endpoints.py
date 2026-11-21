"""
FastAPI router for SimCity AI v1 endpoints.
Matches API_CONTRACT.md and GPD requirements.
"""

import csv
import io
import json
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Query, status
from fastapi.responses import JSONResponse, Response, StreamingResponse

from backend.app.schemas.models import (
    DatasetListItem,
    PolicyChangeCreate,
    PolicyChangeRecord,
    RunRequest,
    RunResultResponse,
    RunStatusResponse,
    ScenarioCreate,
    ScenarioResponse,
)
from backend.app.services.realtime_service import fetch_live_delhi_metrics
from backend.app.services.scenario_service import ScenarioService
from backend.app.workers.runner import JobManager

router = APIRouter(prefix="/api/v1")

# Service singletons
scenario_service = ScenarioService()
job_manager = JobManager(scenario_service=scenario_service)


@router.get("/realtime/delhi", tags=["Realtime"])
def get_live_delhi_status() -> Dict[str, Any]:
    """Get live real-time weather, AQI, and traffic conditions for Central Delhi."""
    return fetch_live_delhi_metrics()


@router.get("/health", tags=["System"])
def health_check() -> Dict[str, Any]:
    """Check service health and model version."""
    return {
        "status": "healthy",
        "service": "SimCity AI Scenario Engine",
        "model_version": "v0.1.0",
        "calibrated": False,
    }


@router.get("/datasets", response_model=List[DatasetListItem], tags=["Datasets"])
def list_datasets() -> List[Dict[str, Any]]:
    """List available city datasets."""
    return scenario_service.list_datasets()


@router.get("/datasets/{dataset_id}/zones", tags=["Datasets"])
def get_dataset_zones(dataset_id: str) -> Dict[str, Any]:
    """Retrieve GeoJSON FeatureCollection of zones for a dataset."""
    try:
        return scenario_service.get_dataset_zones(dataset_id)
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Dataset {dataset_id} not found: {e}")


@router.post("/scenarios", response_model=ScenarioResponse, status_code=status.HTTP_201_CREATED, tags=["Scenarios"])
def create_scenario(payload: ScenarioCreate) -> ScenarioResponse:
    """Create a new scenario draft."""
    try:
        return scenario_service.create_scenario(payload)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/scenarios", response_model=List[ScenarioResponse], tags=["Scenarios"])
def list_scenarios() -> List[ScenarioResponse]:
    """List all scenarios."""
    return scenario_service.list_scenarios()


@router.get("/scenarios/{scenario_id}", response_model=ScenarioResponse, tags=["Scenarios"])
def get_scenario(scenario_id: str) -> ScenarioResponse:
    """Get scenario details and policies."""
    sc = scenario_service.get_scenario(scenario_id)
    if not sc:
        raise HTTPException(status_code=404, detail=f"Scenario {scenario_id} not found")
    return sc


@router.post(
    "/scenarios/{scenario_id}/changes",
    response_model=PolicyChangeRecord,
    status_code=status.HTTP_201_CREATED,
    tags=["Scenarios"],
)
def add_policy_change(scenario_id: str, change: PolicyChangeCreate) -> PolicyChangeRecord:
    """Add a land-use rezoning or transit policy to a scenario."""
    try:
        return scenario_service.add_policy_change(scenario_id, change)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Scenario {scenario_id} not found")
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/runs", response_model=RunStatusResponse, status_code=status.HTTP_202_ACCEPTED, tags=["Simulation"])
def submit_simulation_run(request: RunRequest) -> RunStatusResponse:
    """Submit a paired simulation run to background worker queue."""
    sc = scenario_service.get_scenario(request.scenario_id)
    if not sc:
        raise HTTPException(status_code=404, detail=f"Scenario {request.scenario_id} not found")

    job_status = job_manager.submit_job(request)
    return job_status


@router.get("/runs/{job_id}", response_model=RunStatusResponse, tags=["Simulation"])
def get_run_status(job_id: str) -> RunStatusResponse:
    """Poll execution status and progress of a run."""
    st = job_manager.get_job_status(job_id)
    if not st:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    return st


@router.get("/runs/{job_id}/results", response_model=RunResultResponse, tags=["Simulation"])
def get_run_results(job_id: str) -> Dict[str, Any]:
    """Retrieve full simulation results including yearly metrics, deltas, and provenance."""
    st = job_manager.get_job_status(job_id)
    if not st:
        # Check if saved in persistent store
        res = scenario_service.get_run_result(job_id)
        if res:
            return res
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

    if st.status == "failed":
        raise HTTPException(status_code=500, detail=f"Simulation job failed: {st.error_message}")
    if st.status != "completed":
        raise HTTPException(status_code=409, detail=f"Job {job_id} is still {st.status} ({st.progress_pct}%)")

    res = scenario_service.get_run_result(job_id)
    if not res:
        raise HTTPException(status_code=404, detail=f"Results for job {job_id} not found")
    return res


@router.get("/runs/{job_id}/zones", tags=["Simulation"])
def get_run_zone_metrics(job_id: str, year: int = Query(default=0, ge=0, le=10)) -> Dict[str, Any]:
    """Get per-zone spatial breakdown for a specific simulation year (for timeline slider)."""
    res = scenario_service.get_run_result(job_id)
    if not res:
        raise HTTPException(status_code=404, detail=f"Results for job {job_id} not found")

    zone_metrics = res.get("zone_metrics", {})
    # Note: JSON serialization converts int keys to strings
    year_str = str(year)
    baseline_zones = zone_metrics.get("baseline", {}).get(year_str) or zone_metrics.get("baseline", {}).get(year, [])
    policy_zones = zone_metrics.get("policy", {}).get(year_str) or zone_metrics.get("policy", {}).get(year, [])

    return {
        "job_id": job_id,
        "year": year,
        "baseline_zones": baseline_zones,
        "policy_zones": policy_zones,
    }


@router.get("/runs/{job_id}/export", tags=["Export"])
def export_run_bundle(job_id: str, format: str = Query(default="csv", pattern="^(csv|json)$")) -> Response:
    """Export complete scenario simulation metrics as CSV or JSON."""
    res = scenario_service.get_run_result(job_id)
    if not res:
        raise HTTPException(status_code=404, detail=f"Results for job {job_id} not found")

    if format == "json":
        content = json.dumps(res, indent=2)
        return Response(
            content=content,
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename=simcity_run_{job_id}.json"},
        )

    # CSV Format
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "year",
        "metric",
        "unit",
        "baseline",
        "policy",
        "delta",
    ])

    for y_record in res.get("years", []):
        year = y_record["year"]
        b = y_record["baseline"]
        p = y_record["policy"]
        d = y_record["delta"]

        for m_key in b.keys():
            if m_key == "year":
                continue
            unit = res.get("units", {}).get(m_key, "")
            writer.writerow([
                year,
                m_key,
                unit,
                b.get(m_key, ""),
                p.get(m_key, ""),
                d.get(m_key, ""),
            ])

    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=simcity_run_{job_id}.csv"},
    )
