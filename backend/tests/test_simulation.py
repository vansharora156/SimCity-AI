"""
Tests for Mesa household simulation, deterministic reproducibility, and invariants.
"""

import sys
from pathlib import Path
import pytest

BASE_DIR = Path(__file__).resolve().parents[2]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from backend.spatial.synthetic_city import generate_synthetic_zones
from backend.simulation.model.city_model import CityModel


@pytest.fixture
def sample_zones():
    fc = generate_synthetic_zones(seed=42)
    return [f["properties"] for f in fc["features"]]


def test_simulation_reproducibility(sample_zones):
    """Identical seeds must produce bit-for-bit identical annual outputs."""
    m1 = CityModel(zones_data=sample_zones, agent_count=300, horizon_years=10, seed=123)
    res1 = m1.run_simulation()

    m2 = CityModel(zones_data=sample_zones, agent_count=300, horizon_years=10, seed=123)
    res2 = m2.run_simulation()

    assert res1["city_metrics_by_year"] == res2["city_metrics_by_year"]


def test_population_conservation_invariant(sample_zones):
    """Total population across closed system must remain constant over all 11 snapshots."""
    model = CityModel(zones_data=sample_zones, agent_count=400, horizon_years=10, seed=42)
    res = model.run_simulation()

    initial_pop = res["city_metrics_by_year"][0]["total_population"]
    initial_households = res["city_metrics_by_year"][0]["household_count"]

    assert len(res["city_metrics_by_year"]) == 11, "Must contain exactly 11 snapshots (years 0..10)"

    for snap in res["city_metrics_by_year"]:
        assert snap["total_population"] == initial_pop, "Population conservation invariant violated"
        assert snap["household_count"] == initial_households, "Household count conservation violated"
        assert snap["median_modeled_rent"] > 0
        assert snap["mean_commute_min"] > 0


def test_housing_capacity_invariant(sample_zones):
    """Occupied units must never exceed total housing units in any zone."""
    model = CityModel(zones_data=sample_zones, agent_count=500, horizon_years=10, seed=77)
    res = model.run_simulation()

    for year, zone_list in res["zone_metrics_by_year"].items():
        for z in zone_list:
            occupied = z["housing_units_occupied"]
            total = z["housing_units_total"]
            assert occupied <= total, (
                f"Year {year}, Zone {z['zone_id']} occupancy ({occupied}) exceeded capacity ({total})"
            )
            assert z["vacant_units"] >= 0
            if z["housing_units_total"] > 0:
                assert z["median_rent"] > 0
            else:
                assert z["median_rent"] >= 0
