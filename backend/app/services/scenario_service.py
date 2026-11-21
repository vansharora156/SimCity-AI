"""
Scenario and Dataset Management Service.
Handles scenario CRUD, polygon policy spatial intersection,
and running baseline/policy paired counterfactuals.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional
import uuid

import geopandas as gpd
from shapely.geometry import shape

from backend.app.schemas.models import (
    PolicyChangeCreate,
    PolicyChangeRecord,
    ScenarioCreate,
    ScenarioResponse,
)
from backend.simulation.metrics.collector import (
    DISCLAIMER_TEXT,
    METRIC_UNITS,
    aggregate_multiseed_runs,
    compute_paired_comparison,
)
from backend.simulation.model.city_model import CityModel
from backend.spatial.geometry_ops import (
    intersect_policy_polygon_with_zones,
    validate_geojson_polygon,
)
from backend.spatial.synthetic_city import (
    DEFAULT_DATASET_ID,
    MODEL_VERSION,
    generate_synthetic_zones,
    load_synthetic_gdf,
    save_synthetic_dataset,
)


class ScenarioService:
    """Manages datasets, scenarios, policy geometries, and paired simulation execution."""

    def __init__(self, data_dir: Optional[Path] = None) -> None:
        if data_dir is None:
            self.base_dir = Path(__file__).resolve().parents[3]
            self.data_dir = self.base_dir / "data"
        else:
            self.data_dir = data_dir

        self.scenarios_file = self.data_dir / "scenarios.json"
        self.runs_file = self.data_dir / "runs.json"

        self.scenarios: Dict[str, Dict[str, Any]] = {}
        self.runs: Dict[str, Dict[str, Any]] = {}
        self._load_state()

        # Ensure datasets exist
        self.synthetic_geojson_path = self.data_dir / "synthetic" / "synthetic_city.geojson"
        if not self.synthetic_geojson_path.exists():
            save_synthetic_dataset(self.synthetic_geojson_path)

        self.real_geojson_path = self.data_dir / "processed" / "real_delhi_zones.geojson"
        self._zones_gdf = load_synthetic_gdf(self.synthetic_geojson_path)

    def _load_state(self) -> None:
        if self.scenarios_file.exists():
            try:
                with open(self.scenarios_file, "r", encoding="utf-8") as f:
                    self.scenarios = json.load(f)
            except Exception:
                self.scenarios = {}

        if self.runs_file.exists():
            try:
                with open(self.runs_file, "r", encoding="utf-8") as f:
                    self.runs = json.load(f)
            except Exception:
                self.runs = {}

    def _save_state(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        with open(self.scenarios_file, "w", encoding="utf-8") as f:
            json.dump(self.scenarios, f, indent=2)
        with open(self.runs_file, "w", encoding="utf-8") as f:
            json.dump(self.runs, f, indent=2)

    def list_datasets(self) -> List[Dict[str, Any]]:
        """List all available datasets (synthetic and real OSM)."""
        datasets = []
        # 1. Real Central Delhi
        if self.real_geojson_path.exists():
            try:
                with open(self.real_geojson_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    meta = data.get("metadata", {})
                    datasets.append({
                        "dataset_id": "real-delhi-cp-v1",
                        "label": meta.get("label", "Central Delhi (Connaught Place) — Real OpenStreetMap"),
                        "geography": meta.get("geography", "New Delhi, NCT, India"),
                        "crs": "EPSG:4326",
                        "zone_count": meta.get("zone_count", 25),
                        "model_version": MODEL_VERSION,
                    })
            except Exception:
                pass

        # 2. Synthetic baseline
        datasets.append(self.get_dataset_info(DEFAULT_DATASET_ID))
        return datasets

    def get_dataset_info(self, dataset_id: str = DEFAULT_DATASET_ID) -> Dict[str, Any]:
        """Return dataset metadata."""
        if dataset_id == "real-delhi-cp-v1" and self.real_geojson_path.exists():
            with open(self.real_geojson_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                meta = data.get("metadata", {})
                return {
                    "dataset_id": "real-delhi-cp-v1",
                    "label": meta.get("label", "Central Delhi (Connaught Place) — Real OpenStreetMap"),
                    "geography": meta.get("geography", "New Delhi, NCT, India"),
                    "crs": "EPSG:4326",
                    "zone_count": meta.get("zone_count", 25),
                    "model_version": MODEL_VERSION,
                }

        return {
            "dataset_id": DEFAULT_DATASET_ID,
            "label": "Synthetic 6x6 Urban Test Grid",
            "geography": "Synthetic Metropole",
            "crs": "EPSG:4326",
            "zone_count": len(self._zones_gdf),
            "model_version": MODEL_VERSION,
        }

    def get_dataset_zones(self, dataset_id: str = DEFAULT_DATASET_ID) -> Dict[str, Any]:
        """Return GeoJSON FeatureCollection for the dataset."""
        if dataset_id == "real-delhi-cp-v1" and self.real_geojson_path.exists():
            with open(self.real_geojson_path, "r", encoding="utf-8") as f:
                return json.load(f)

        with open(self.synthetic_geojson_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def create_scenario(self, request: ScenarioCreate) -> ScenarioResponse:
        """Create a new scenario."""
        scenario_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()

        record = {
            "scenario_id": scenario_id,
            "name": request.name,
            "dataset_id": request.dataset_id,
            "description": request.description,
            "policy_changes": [],
            "created_at": now,
        }
        self.scenarios[scenario_id] = record
        self._save_state()

        return ScenarioResponse(**record)

    def get_scenario(self, scenario_id: str) -> Optional[ScenarioResponse]:
        """Retrieve a scenario by ID."""
        record = self.scenarios.get(scenario_id)
        if not record:
            return None
        return ScenarioResponse(**record)

    def list_scenarios(self) -> List[ScenarioResponse]:
        """List all scenarios."""
        return [ScenarioResponse(**rec) for rec in self.scenarios.values()]

    def add_policy_change(
        self, scenario_id: str, change: PolicyChangeCreate
    ) -> PolicyChangeRecord:
        """
        Add a policy change to scenario.
        If geometry is provided, intersects with zones layer to find affected zones.
        """
        if scenario_id not in self.scenarios:
            raise KeyError(f"Scenario {scenario_id} not found")

        change_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()
        affected_zones: List[Dict[str, Any]] = []

        if change.geometry:
            geom_dict = change.geometry.model_dump()
            is_valid, err_msg, poly = validate_geojson_polygon(geom_dict)
            if not is_valid or poly is None:
                raise ValueError(f"Invalid policy geometry: {err_msg}")

            affected_zones = intersect_policy_polygon_with_zones(
                zones_gdf=self._zones_gdf,
                policy_polygon=poly,
            )
        elif change.affected_zone_ids:
            # Explicit zone IDs specified
            for zid in change.affected_zone_ids:
                matches = self._zones_gdf[self._zones_gdf["zone_id"] == zid]
                if not matches.empty:
                    row = matches.iloc[0]
                    affected_zones.append({
                        "zone_id": zid,
                        "row": int(row.get("row", 0)),
                        "col": int(row.get("col", 0)),
                        "overlap_ratio": 1.0,
                        "original_land_use": str(row["land_use"]),
                        "original_housing_units": int(row["housing_units_total"]),
                        "original_jobs_capacity": int(row["jobs_capacity"]),
                    })

        record = PolicyChangeRecord(
            change_id=change_id,
            scenario_id=scenario_id,
            policy_type=change.policy_type.value,
            effective_year=change.effective_year,
            construction_lag_years=change.construction_lag_years,
            attributes=change.attributes,
            geometry=change.geometry.model_dump() if change.geometry else None,
            affected_zones=affected_zones,
            created_at=now,
        )

        self.scenarios[scenario_id]["policy_changes"].append(record.model_dump())
        self._save_state()
        return record

    def run_paired_simulation(
        self,
        job_id: str,
        scenario_id: str,
        seeds: List[int],
        horizon_years: int = 10,
        agent_count: int = 1000,
        progress_callback: Optional[Callable[[int], None]] = None,
    ) -> Dict[str, Any]:
        """
        Execute paired baseline and policy simulation across provided seeds.
        """
        scenario = self.scenarios.get(scenario_id)
        if not scenario:
            raise KeyError(f"Scenario {scenario_id} not found")

        policies = scenario.get("policy_changes", [])

        # Load fresh zone records
        fc = self.get_dataset_zones(scenario.get("dataset_id", DEFAULT_DATASET_ID))
        zones_data = [f["properties"] for f in fc["features"]]

        total_steps = len(seeds) * 2
        completed_steps = 0

        paired_runs: List[Dict[str, Any]] = []
        first_seed_zone_metrics: Dict[str, Any] = {}

        for seed in seeds:
            # 1. Baseline Run (no policies)
            base_model = CityModel(
                zones_data=zones_data,
                agent_count=agent_count,
                horizon_years=horizon_years,
                policy_changes=[],
                seed=seed,
            )
            base_result = base_model.run_simulation()
            completed_steps += 1
            if progress_callback:
                progress_callback(int((completed_steps / total_steps) * 90))

            # 2. Policy Run (active policies with matching seed)
            policy_model = CityModel(
                zones_data=zones_data,
                agent_count=agent_count,
                horizon_years=horizon_years,
                policy_changes=policies,
                seed=seed,
            )
            policy_result = policy_model.run_simulation()
            completed_steps += 1
            if progress_callback:
                progress_callback(int((completed_steps / total_steps) * 90))

            # Compute year-by-year paired comparison
            comparison = compute_paired_comparison(
                baseline_years=base_result["city_metrics_by_year"],
                policy_years=policy_result["city_metrics_by_year"],
            )

            paired_runs.append({
                "seed": seed,
                "yearly_comparison": comparison,
                "baseline_raw": base_result,
                "policy_raw": policy_result,
            })

            if not first_seed_zone_metrics:
                first_seed_zone_metrics = {
                    "baseline": base_result["zone_metrics_by_year"],
                    "policy": policy_result["zone_metrics_by_year"],
                }

        # Multi-seed uncertainty aggregation
        uncertainty = aggregate_multiseed_runs(paired_runs) if len(seeds) > 1 else None

        result_payload = {
            "job_id": job_id,
            "scenario_id": scenario_id,
            "status": "completed",
            "metadata": {
                "model_version": MODEL_VERSION,
                "data_version": scenario.get("dataset_id", DEFAULT_DATASET_ID),
                "seeds": seeds,
                "horizon_years": horizon_years,
                "agent_count": agent_count,
                "policy_count": len(policies),
                "empirically_calibrated": False,
            },
            "units": METRIC_UNITS,
            "years": paired_runs[0]["yearly_comparison"],
            "zone_metrics": first_seed_zone_metrics,
            "uncertainty": uncertainty,
            "warnings": [
                "Illustrative synthetic simulation; not a validated empirical forecast.",
                "Results reflect agent behavioral assumptions and stylized spatial accessibility.",
            ],
            "completed_at": datetime.now(timezone.utc).isoformat(),
        }

        # Store in runs cache
        self.runs[job_id] = result_payload
        self._save_state()

        if progress_callback:
            progress_callback(100)

        return result_payload

    def get_run_result(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve stored simulation results by job_id."""
        return self.runs.get(job_id)
