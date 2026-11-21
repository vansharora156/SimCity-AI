"""
Pydantic contracts and API schemas for SimCity AI.
Implements API_CONTRACT.md and GPD/REQUIREMENTS.md.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field


class PolicyType(str, Enum):
    REZONE = "rezone"
    TRANSIT_CORRIDOR = "transit_corridor"
    DENSITY_BONUS = "density_bonus"


class LandUseType(str, Enum):
    RESIDENTIAL = "residential"
    COMMERCIAL = "commercial"
    INDUSTRIAL = "industrial"
    MIXED_USE = "mixed_use"
    PARK = "park"


class PolygonGeometry(BaseModel):
    type: str = "Polygon"
    coordinates: List[List[List[float]]]


class PolicyChangeCreate(BaseModel):
    scenario_id: Optional[str] = None
    policy_type: PolicyType = PolicyType.REZONE
    effective_year: int = Field(default=2, ge=0, le=10)
    construction_lag_years: int = Field(default=1, ge=0, le=5)
    attributes: Dict[str, Any] = Field(
        default_factory=lambda: {
            "new_land_use": "residential",
            "additional_housing_units": 150,
        }
    )
    geometry: Optional[PolygonGeometry] = None
    affected_zone_ids: Optional[List[str]] = None


class PolicyChangeRecord(BaseModel):
    change_id: str
    scenario_id: str
    policy_type: str
    effective_year: int
    construction_lag_years: int
    attributes: Dict[str, Any]
    geometry: Optional[Dict[str, Any]] = None
    affected_zones: List[Dict[str, Any]] = Field(default_factory=list)
    created_at: str


class ScenarioCreate(BaseModel):
    name: str = "Scenario A: Mixed-use Expansion"
    dataset_id: str = "synthetic-6x6-v1"
    description: Optional[str] = "Evaluate rezoning commercial/industrial fringe into high-density residential"


class ScenarioResponse(BaseModel):
    scenario_id: str
    name: str
    dataset_id: str
    description: Optional[str]
    policy_changes: List[PolicyChangeRecord] = Field(default_factory=list)
    created_at: str


class RunRequest(BaseModel):
    scenario_id: str
    mode: str = "paired_comparison"
    seeds: List[int] = Field(default_factory=lambda: [42])
    horizon_years: int = Field(default=10, ge=1, le=10)
    agent_count: int = Field(default=1000, ge=50, le=5000)


class RunStatusResponse(BaseModel):
    job_id: str
    scenario_id: str
    status: str  # "queued", "running", "completed", "failed"
    progress_pct: int = 0
    status_url: str
    error_message: Optional[str] = None
    created_at: str
    completed_at: Optional[str] = None


class YearlyMetricRecord(BaseModel):
    year: int
    total_population: int
    household_count: int
    median_modeled_rent: float
    mean_commute_min: float
    cost_burdened_share_pct: float
    relocation_rate_pct: float
    displacement_risk_pct: float


class PairedYearRecord(BaseModel):
    year: int
    baseline: Dict[str, Any]
    policy: Dict[str, Any]
    delta: Dict[str, Any]


class RunResultResponse(BaseModel):
    job_id: str
    scenario_id: str
    status: str
    metadata: Dict[str, Any]
    units: Dict[str, str]
    years: List[PairedYearRecord]
    uncertainty: Optional[Dict[str, Any]] = None
    warnings: List[str] = Field(default_factory=list)


class DatasetListItem(BaseModel):
    dataset_id: str
    label: str
    geography: str
    crs: str
    zone_count: int
    model_version: str
