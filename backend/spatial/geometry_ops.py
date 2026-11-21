"""
Spatial geometry operations: CRS transformations, polygon intersections,
and network travel-time calculations.
"""

from typing import Any, Dict, List, Optional, Tuple
import geopandas as gpd
import numpy as np
import shapely.geometry
from shapely.geometry import Point, Polygon, shape
from shapely.ops import transform
import pyproj

PROJECTED_CRS = "EPSG:3857"  # Web Mercator for metric distance/area operations
WGS84_CRS = "EPSG:4326"


def validate_geojson_polygon(geom_dict: Dict[str, Any]) -> Tuple[bool, Optional[str], Optional[Polygon]]:
    """
    Validate GeoJSON geometry dict. Ensures it is a valid, non-empty Polygon or MultiPolygon.
    """
    try:
        geom = shape(geom_dict)
    except Exception as e:
        return False, f"Invalid geometry syntax: {e}", None

    if not geom.is_valid:
        # Attempt simple buffer(0) fix if possible
        repaired = geom.buffer(0)
        if repaired.is_valid and not repaired.is_empty:
            geom = repaired
        else:
            return False, "Geometry is self-intersecting or invalid", None

    if geom.is_empty:
        return False, "Geometry is empty", None

    if not isinstance(geom, (Polygon, shapely.geometry.MultiPolygon)):
        return False, f"Expected Polygon or MultiPolygon, got {geom.geom_type}", None

    return True, None, geom


def calculate_metric_areas_sqkm(gdf: gpd.GeoDataFrame) -> gpd.GeoSeries:
    """Calculate area in square kilometers using projected metric CRS (EPSG:3857)."""
    if gdf.crs is None:
        gdf = gdf.set_crs(WGS84_CRS)
    projected = gdf.to_crs(PROJECTED_CRS)
    # 1 km^2 = 1,000,000 m^2
    areas_sqkm = projected.geometry.area / 1_000_000.0
    return areas_sqkm.round(4)


def build_travel_time_matrix(
    zone_records: List[Dict[str, Any]],
    base_speed_kmh: float = 25.0,
    transit_corridor_zones: Optional[List[str]] = None,
    transit_speed_multiplier: float = 1.75,
) -> Dict[str, Dict[str, float]]:
    """
    Calculate an N x N travel time matrix (in minutes) between all zone centroids.
    Uses Manhattan network distance (grid street proxy).
    If transit_corridor_zones are defined, travel between those zones benefits from
    an improved speed multiplier.
    """
    matrix: Dict[str, Dict[str, float]] = {}
    corridor_set = set(transit_corridor_zones or [])

    # Approx km per degree lat/lon at ~28.6 lat
    km_per_lat = 111.0
    km_per_lon = 97.0

    coords: Dict[str, Tuple[float, float]] = {}
    for z in zone_records:
        zid = z["zone_id"]
        coords[zid] = (z.get("center_lat", 0.0), z.get("center_lon", 0.0))

    for z1 in zone_records:
        id1 = z1["zone_id"]
        matrix[id1] = {}
        lat1, lon1 = coords[id1]

        for z2 in zone_records:
            id2 = z2["zone_id"]
            if id1 == id2:
                # Internal zone travel time: intra-zone commute proxy
                matrix[id1][id2] = 5.0  # 5 min inside own zone
                continue

            lat2, lon2 = coords[id2]
            # Manhattan distance in km (grid proxy)
            d_lat_km = abs(lat1 - lat2) * km_per_lat
            d_lon_km = abs(lon1 - lon2) * km_per_lon
            dist_km = d_lat_km + d_lon_km

            speed = base_speed_kmh
            # If both zones connect to the transit corridor, speed is enhanced
            if id1 in corridor_set and id2 in corridor_set:
                speed *= transit_speed_multiplier

            # Time in minutes = (distance / speed) * 60 + congestion/transfer buffer
            time_min = (dist_km / max(5.0, speed)) * 60.0 + 3.0
            matrix[id1][id2] = round(max(5.0, time_min), 2)

    return matrix


def intersect_policy_polygon_with_zones(
    zones_gdf: gpd.GeoDataFrame,
    policy_polygon: Polygon,
    min_overlap_ratio: float = 0.20,
) -> List[Dict[str, Any]]:
    """
    Intersect a user-drawn policy polygon with the zones layer.
    Returns a list of affected zones with their overlap ratio and zone_id.
    """
    if zones_gdf.crs is None:
        zones_gdf = zones_gdf.set_crs(WGS84_CRS)

    affected: List[Dict[str, Any]] = []

    for idx, row in zones_gdf.iterrows():
        zone_geom = row.geometry
        if not zone_geom.intersects(policy_polygon):
            continue

        intersection = zone_geom.intersection(policy_polygon)
        if intersection.is_empty:
            continue

        overlap_area = intersection.area
        total_area = zone_geom.area
        ratio = overlap_area / max(1e-12, total_area)

        # Include if area overlap ratio >= threshold or zone centroid is inside polygon
        if ratio >= min_overlap_ratio or policy_polygon.contains(zone_geom.centroid):
            affected.append({
                "zone_id": str(row["zone_id"]),
                "row": int(row.get("row", 0)),
                "col": int(row.get("col", 0)),
                "overlap_ratio": round(float(ratio), 4),
                "original_land_use": str(row["land_use"]),
                "original_housing_units": int(row["housing_units_total"]),
                "original_jobs_capacity": int(row["jobs_capacity"]),
            })

    return affected
