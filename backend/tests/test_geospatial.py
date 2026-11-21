"""
Tests for geospatial data, CRS transformations, and polygon intersections.
"""

import sys
from pathlib import Path
import pytest
from shapely.geometry import Polygon

# Ensure SimCity_AI root is on path
BASE_DIR = Path(__file__).resolve().parents[2]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from backend.spatial.synthetic_city import generate_synthetic_zones, load_synthetic_gdf
from backend.spatial.geometry_ops import (
    calculate_metric_areas_sqkm,
    build_travel_time_matrix,
    intersect_policy_polygon_with_zones,
    validate_geojson_polygon,
)


def test_generate_synthetic_zones():
    fc = generate_synthetic_zones(rows=6, cols=6, seed=42)
    assert fc["type"] == "FeatureCollection"
    assert len(fc["features"]) == 36

    zone_ids = [f["properties"]["zone_id"] for f in fc["features"]]
    assert len(set(zone_ids)) == 36, "All zone IDs must be unique"

    for f in fc["features"]:
        props = f["properties"]
        assert props["housing_units_total"] >= 0
        assert props["jobs_capacity"] >= 0
        assert props["baseline_monthly_rent"] >= 0
        assert 0.0 <= props["access_score"] <= 1.0


def test_metric_areas_calculation():
    gdf = load_synthetic_gdf()
    assert len(gdf) == 36
    areas = calculate_metric_areas_sqkm(gdf)
    assert len(areas) == 36
    # Each cell is 0.01 deg lat x 0.01 deg lon, approx 1.0 to 1.5 sqkm
    for a in areas:
        assert 0.5 < a < 2.5, f"Expected realistic area in sq km, got {a}"


def test_travel_time_matrix():
    fc = generate_synthetic_zones(seed=42)
    zones = [f["properties"] for f in fc["features"]]
    matrix = build_travel_time_matrix(zones, base_speed_kmh=25.0)

    # 36x36 matrix
    assert len(matrix) == 36
    for zid, dests in matrix.items():
        assert len(dests) == 36
        assert dests[zid] == 5.0  # internal zone travel time
        for d_id, time_min in dests.items():
            assert time_min >= 5.0


def test_polygon_intersection_and_validation():
    # Valid polygon over center zones (approx 77.20 to 77.22, 28.60 to 28.62)
    valid_poly_dict = {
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
    }

    is_valid, err, poly = validate_geojson_polygon(valid_poly_dict)
    assert is_valid is True
    assert err is None
    assert poly is not None

    gdf = load_synthetic_gdf()
    affected = intersect_policy_polygon_with_zones(gdf, poly, min_overlap_ratio=0.1)
    assert len(affected) > 0, "Drawn polygon must intersect at least one zone"
    for aff in affected:
        assert "zone_id" in aff
        assert aff["overlap_ratio"] > 0


def test_invalid_polygon_rejected():
    # Non-polygon or empty
    invalid_dict = {"type": "LineString", "coordinates": [[0, 0], [1, 1]]}
    is_valid, err, _ = validate_geojson_polygon(invalid_dict)
    assert is_valid is False
    assert "Expected Polygon" in err
