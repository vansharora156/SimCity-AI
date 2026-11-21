"""
Integration tests for FastAPI endpoints.
Tests scenario creation, policy addition, async job submission, polling, and results retrieval.
"""

import sys
import time
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

BASE_DIR = Path(__file__).resolve().parents[2]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from backend.app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "model_version" in data


def test_list_datasets_and_zones():
    res = client.get("/api/v1/datasets")
    assert res.status_code == 200
    datasets = res.json()
    assert len(datasets) >= 2  # Real Delhi and Synthetic grid

    # Test synthetic dataset
    res_syn = client.get("/api/v1/datasets/synthetic-6x6-v1/zones")
    assert res_syn.status_code == 200
    fc_syn = res_syn.json()
    assert len(fc_syn["features"]) == 36

    # Test real Delhi OpenStreetMap dataset (expanded 36 zones, 3900+ buildings)
    res_delhi = client.get("/api/v1/datasets/real-delhi-cp-v1/zones")
    assert res_delhi.status_code == 200
    fc_delhi = res_delhi.json()
    assert len(fc_delhi["features"]) == 36
    assert fc_delhi["metadata"]["source"].startswith("OpenStreetMap")


def test_live_realtime_metrics():
    res = client.get("/api/v1/realtime/delhi")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "online"
    assert "aqi_us" in data
    assert "temperature_c" in data
    assert "pm2_5" in data


def test_scenario_creation_and_policy():
    # 1. Create scenario
    res_sc = client.post(
        "/api/v1/scenarios",
        json={
            "name": "Integration Test Scenario",
            "dataset_id": "synthetic-6x6-v1",
            "description": "Automated integration test",
        },
    )
    assert res_sc.status_code == 201
    sc_data = res_sc.json()
    scenario_id = sc_data["scenario_id"]
    assert scenario_id is not None

    # 2. Add policy change with valid polygon
    poly_payload = {
        "scenario_id": scenario_id,
        "policy_type": "rezone",
        "effective_year": 2,
        "construction_lag_years": 1,
        "attributes": {
            "new_land_use": "residential",
            "additional_housing_units": 100,
        },
        "geometry": {
            "type": "Polygon",
            "coordinates": [
                [
                    [77.205, 28.610],
                    [77.225, 28.610],
                    [77.225, 28.625],
                    [77.205, 28.625],
                    [77.205, 28.610],
                ]
            ],
        },
    }
    res_pol = client.post(f"/api/v1/scenarios/{scenario_id}/changes", json=poly_payload)
    assert res_pol.status_code == 201
    pol_data = res_pol.json()
    assert pol_data["change_id"] is not None
    assert len(pol_data["affected_zones"]) > 0


def test_invalid_policy_geometry_returns_422():
    res_sc = client.post(
        "/api/v1/scenarios",
        json={"name": "Bad Geometry Test", "dataset_id": "synthetic-6x6-v1"},
    )
    sc_id = res_sc.json()["scenario_id"]

    bad_payload = {
        "scenario_id": sc_id,
        "policy_type": "rezone",
        "effective_year": 2,
        "geometry": {
            "type": "LineString",
            "coordinates": [[0, 0], [1, 1]],
        },
    }
    res = client.post(f"/api/v1/scenarios/{sc_id}/changes", json=bad_payload)
    assert res.status_code == 422


def test_full_simulation_run_lifecycle():
    # 1. Create scenario
    res_sc = client.post(
        "/api/v1/scenarios",
        json={"name": "Run Lifecycle Scenario", "dataset_id": "synthetic-6x6-v1"},
    )
    sc_id = res_sc.json()["scenario_id"]

    # 2. Add simple zone policy
    client.post(
        f"/api/v1/scenarios/{sc_id}/changes",
        json={
            "scenario_id": sc_id,
            "policy_type": "rezone",
            "effective_year": 2,
            "construction_lag_years": 0,
            "affected_zone_ids": ["Z10", "Z11"],
            "attributes": {"additional_housing_units": 80, "new_land_use": "residential"},
        },
    )

    # 3. Submit simulation run
    run_payload = {
        "scenario_id": sc_id,
        "mode": "paired_comparison",
        "seeds": [42],
        "horizon_years": 10,
        "agent_count": 300,
    }
    res_run = client.post("/api/v1/runs", json=run_payload)
    assert res_run.status_code == 202
    job_info = res_run.json()
    job_id = job_info["job_id"]
    assert job_id is not None

    # 4. Poll until completed (timeout 15 seconds)
    status = "queued"
    for _ in range(30):
        res_poll = client.get(f"/api/v1/runs/{job_id}")
        assert res_poll.status_code == 200
        poll_data = res_poll.json()
        status = poll_data["status"]
        if status in ["completed", "failed"]:
            break
        time.sleep(0.5)

    assert status == "completed", f"Job failed or timed out: {poll_data.get('error_message')}"

    # 5. Fetch results
    res_results = client.get(f"/api/v1/runs/{job_id}/results")
    assert res_results.status_code == 200
    res_json = res_results.json()
    assert len(res_json["years"]) == 11
    assert "units" in res_json
    assert "warnings" in res_json

    # 6. Fetch zone metrics for year slider
    res_zones = client.get(f"/api/v1/runs/{job_id}/zones?year=3")
    assert res_zones.status_code == 200
    assert "baseline_zones" in res_zones.json()

    # 7. Test CSV export
    res_csv = client.get(f"/api/v1/runs/{job_id}/export?format=csv")
    assert res_csv.status_code == 200
    assert "text/csv" in res_csv.headers["content-type"]
    assert "median_modeled_rent" in res_csv.text
