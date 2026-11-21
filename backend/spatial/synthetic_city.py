"""
Synthetic City Grid Generator (Phase 1 & 2).
Generates a deterministic 6x6 grid of 36 zones in EPSG:4326 with realistic attributes,
projected metric calculations in EPSG:3857, and GeoJSON export.
"""

import json
import math
import random
from pathlib import Path
from typing import Any, Dict, List, Optional
import geopandas as gpd
from shapely.geometry import Polygon, mapping

DEFAULT_DATASET_ID = "synthetic-6x6-v1"
MODEL_VERSION = "v0.1.0"

# Center around an illustrative coordinate (e.g. 77.2090, 28.6139)
DEFAULT_CENTER_LON = 77.2090
DEFAULT_CENTER_LAT = 28.6139
CELL_SIZE_DEG = 0.01  # roughly 1.1 km per cell in latitude


def generate_synthetic_zones(
    rows: int = 6,
    cols: int = 6,
    center_lon: float = DEFAULT_CENTER_LON,
    center_lat: float = DEFAULT_CENTER_LAT,
    cell_size_deg: float = CELL_SIZE_DEG,
    seed: int = 42,
) -> Dict[str, Any]:
    """
    Generate a deterministic 6x6 grid of zones as a GeoJSON FeatureCollection (EPSG:4326).
    """
    rng = random.Random(seed)
    features: List[Dict[str, Any]] = []

    start_lon = center_lon - (cols / 2.0) * cell_size_deg
    start_lat = center_lat - (rows / 2.0) * cell_size_deg

    center_r = (rows - 1) / 2.0
    center_c = (cols - 1) / 2.0
    max_dist = math.hypot(center_r, center_c)

    for r in range(rows):
        for c in range(cols):
            idx = r * cols + c + 1
            zone_id = f"Z{idx:02d}"

            min_lon = start_lon + c * cell_size_deg
            max_lon = min_lon + cell_size_deg
            min_lat = start_lat + r * cell_size_deg
            max_lat = min_lat + cell_size_deg

            # Polygon coordinates in GeoJSON format [lon, lat]
            poly = Polygon([
                (min_lon, min_lat),
                (max_lon, min_lat),
                (max_lon, max_lat),
                (min_lon, max_lat),
                (min_lon, min_lat),
            ])

            # Distance from center for urban gradient
            dist_to_center = math.hypot(r - center_r, c - center_c) / max(1.0, max_dist)
            # Access score: higher near center (0.2 to 0.95)
            access_score = round(max(0.1, 1.0 - 0.75 * dist_to_center + rng.uniform(-0.05, 0.05)), 3)

            # Land use distribution pattern:
            # Center zones -> Commercial / Mixed use
            # Ring 1 -> Residential / Mixed use
            # Outer edges -> Residential / Industrial / Park
            if dist_to_center < 0.35:
                # Core center
                land_use = rng.choices(["commercial", "mixed_use", "residential"], weights=[0.55, 0.35, 0.10])[0]
            elif dist_to_center < 0.65:
                # Inner ring
                land_use = rng.choices(["residential", "mixed_use", "commercial"], weights=[0.60, 0.25, 0.15])[0]
            else:
                # Periphery
                land_use = rng.choices(["residential", "industrial", "park"], weights=[0.60, 0.25, 0.15])[0]

            if land_use == "residential":
                housing_units = rng.randint(140, 260)
                jobs_capacity = rng.randint(10, 40)
                base_rent = round(16000 + (1.0 - dist_to_center) * 9000 + rng.uniform(-1000, 1000))
            elif land_use == "mixed_use":
                housing_units = rng.randint(70, 140)
                jobs_capacity = rng.randint(90, 180)
                base_rent = round(18000 + (1.0 - dist_to_center) * 11000 + rng.uniform(-1000, 1000))
            elif land_use == "commercial":
                housing_units = 0
                jobs_capacity = rng.randint(220, 450)
                base_rent = round(22000 + (1.0 - dist_to_center) * 12000)
            elif land_use == "industrial":
                housing_units = 0
                jobs_capacity = rng.randint(150, 320)
                base_rent = round(11000 + rng.uniform(-1000, 1000))
            else:  # park
                housing_units = 0
                jobs_capacity = rng.randint(5, 20)
                base_rent = 0

            feature = {
                "type": "Feature",
                "id": zone_id,
                "geometry": mapping(poly),
                "properties": {
                    "zone_id": zone_id,
                    "name": f"Zone {zone_id} ({r},{c})",
                    "row": r,
                    "col": c,
                    "land_use": land_use,
                    "housing_units_total": housing_units,
                    "housing_units_occupied": 0,
                    "jobs_capacity": jobs_capacity,
                    "baseline_monthly_rent": base_rent,
                    "access_score": access_score,
                    "center_lon": round((min_lon + max_lon) / 2.0, 6),
                    "center_lat": round((min_lat + max_lat) / 2.0, 6),
                    "data_quality": "synthetic_verified",
                },
            }
            features.append(feature)

    feature_collection = {
        "type": "FeatureCollection",
        "metadata": {
            "dataset_id": DEFAULT_DATASET_ID,
            "label": "Synthetic 6x6 Urban Test Grid",
            "crs": "EPSG:4326",
            "model_version": MODEL_VERSION,
            "seed": seed,
            "rows": rows,
            "cols": cols,
            "zone_count": len(features),
        },
        "features": features,
    }
    return feature_collection


def save_synthetic_dataset(output_path: Optional[Path] = None, seed: int = 42) -> Path:
    """Generate and save the synthetic city dataset to GeoJSON."""
    if output_path is None:
        base_dir = Path(__file__).resolve().parents[2]
        output_path = base_dir / "data" / "synthetic" / "synthetic_city.geojson"

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fc = generate_synthetic_zones(seed=seed)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(fc, f, indent=2)

    return output_path


def load_synthetic_gdf(geojson_path: Optional[Path] = None) -> gpd.GeoDataFrame:
    """Load the synthetic zones as a GeoPandas GeoDataFrame with EPSG:4326."""
    if geojson_path is None or not geojson_path.exists():
        geojson_path = save_synthetic_dataset()
    gdf = gpd.read_file(geojson_path)
    if gdf.crs is None:
        gdf.set_crs(epsg=4326, inplace=True)
    return gdf
