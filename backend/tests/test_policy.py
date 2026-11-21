"""
Tests for Policy changes, construction lags, and paired counterfactual deltas.
"""

import sys
from pathlib import Path
import pytest

BASE_DIR = Path(__file__).resolve().parents[2]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from backend.spatial.synthetic_city import generate_synthetic_zones
from backend.simulation.model.city_model import CityModel
from backend.simulation.metrics.collector import compute_paired_comparison


@pytest.fixture
def sample_zones():
    fc = generate_synthetic_zones(seed=42)
    return [f["properties"] for f in fc["features"]]


def test_no_op_policy_yields_zero_delta(sample_zones):
    """An empty or no-op policy must produce delta = 0 for all metrics and years."""
    baseline_model = CityModel(zones_data=sample_zones, agent_count=300, horizon_years=10, seed=42)
    base_res = baseline_model.run_simulation()

    # Model with empty policy list
    noop_model = CityModel(
        zones_data=sample_zones,
        agent_count=300,
        horizon_years=10,
        policy_changes=[],
        seed=42,
    )
    noop_res = noop_model.run_simulation()

    comparison = compute_paired_comparison(
        baseline_years=base_res["city_metrics_by_year"],
        policy_years=noop_res["city_metrics_by_year"],
    )

    for item in comparison:
        for metric, delta_val in item["delta"].items():
            assert delta_val == 0.0, f"No-op policy delta for {metric} in year {item['year']} must be 0"


def test_construction_lag_invariance(sample_zones):
    """
    A policy with effective_year=3 and construction_lag_years=1 must have
    ZERO impact on years 0, 1, 2, 3. Impact can only begin at year >= 4.
    """
    policy = {
        "policy_id": "test-rezone-lag",
        "policy_type": "rezone",
        "effective_year": 3,
        "construction_lag_years": 1,  # active at year 4
        "affected_zones": ["Z01", "Z02"],
        "attributes": {
            "new_land_use": "residential",
            "additional_housing_units": 200,
        },
    }

    base_model = CityModel(zones_data=sample_zones, agent_count=400, horizon_years=10, seed=99)
    base_res = base_model.run_simulation()

    policy_model = CityModel(
        zones_data=sample_zones,
        agent_count=400,
        horizon_years=10,
        policy_changes=[policy],
        seed=99,
    )
    policy_res = policy_model.run_simulation()

    comparison = compute_paired_comparison(
        baseline_years=base_res["city_metrics_by_year"],
        policy_years=policy_res["city_metrics_by_year"],
    )

    # Years 0..3 must have identical metrics (delta == 0)
    for item in comparison[:4]:
        year = item["year"]
        assert year < 4
        for metric, delta_val in item["delta"].items():
            assert delta_val == 0.0, f"Year {year} had pre-opening delta for {metric}: {delta_val}"


def test_rezoning_increases_capacity(sample_zones):
    """Rezoning policy should increase housing capacity in target zones."""
    target_zone = "Z07"
    initial_cap = next(z["housing_units_total"] for z in sample_zones if z["zone_id"] == target_zone)

    policy = {
        "policy_id": "test-add-units",
        "policy_type": "rezone",
        "effective_year": 1,
        "construction_lag_years": 0,
        "affected_zones": [target_zone],
        "attributes": {
            "additional_housing_units": 150,
            "new_land_use": "residential",
        },
    }

    model = CityModel(
        zones_data=sample_zones,
        agent_count=400,
        horizon_years=5,
        policy_changes=[policy],
        seed=42,
    )
    res = model.run_simulation()

    # Check target zone capacity at year 1..5
    year_1_zones = res["zone_metrics_by_year"][1]
    z_after = next(z for z in year_1_zones if z["zone_id"] == target_zone)
    assert z_after["housing_units_total"] == initial_cap + 150
