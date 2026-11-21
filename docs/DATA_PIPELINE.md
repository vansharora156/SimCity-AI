# GEOPANDAS (`gpd`) DATA PIPELINE

## Proposed files (not created by this document pack)
```text
data/raw/<provider>/<retrieved_at>/*.geojson|*.gpkg|*.csv
data/interim/zones_projected.parquet
data/processed/zones.geojson
data/processed/buildings.parquet
data/processed/road_graph.graphml
data/processed/manifest.json
```

## Pipeline stages
1. **Ingest** GeoJSON/GPKG/CSV with provenance, checksum and immutable original files.
2. **Audit** CRS, null geometry, invalid polygons, duplicate IDs, missing tags, temporal mismatch.
3. **Project** to a metric CRS with `.estimate_utm_crs()` or a studied local CRS; compute area/length only there.
4. **Normalize** `zone_id`, allowed `land_use` enum, derived accessibility and capacity estimates.
5. **Spatial join** building centroids to zoning polygons; use deterministic handling of boundary ties.
6. **Road graph** construct/load from OSMnx; precompute travel-cost matrix for zone centroids (cache!).
7. **Export** GeoJSON in EPSG:4326 for frontend; Parquet/GeoPackage for accurate backend processing.
8. **Validate** totals, unique IDs, coordinate range, housing capacities, and every output's data source.

## Code sketch — does not execute without a dataset
```python
from pathlib import Path
import geopandas as gpd

src = Path("data/raw/zones.geojson")
if not src.exists():
    raise FileNotFoundError("Add a verified study-area zones dataset first")

zones = gpd.read_file(src)
assert zones.crs is not None, "Source must declare CRS"
assert zones.geometry.notna().all()
assert zones.is_valid.all(), "Investigate invalid geometries"
assert zones["zone_id"].is_unique
projected = zones.to_crs(zones.estimate_utm_crs())
projected["area_m2"] = projected.geometry.area
# Retain projected version for area/intersections
projected.to_parquet("data/interim/zones_projected.parquet")
projected.to_crs("EPSG:4326").to_file("data/processed/zones.geojson", driver="GeoJSON")
```

## OSMnx implementation sketch
```python
import osmnx as ox

place = "<selected study area>"  # Replace after bounding scope
G = ox.graph_from_place(place, network_type="drive")
# Avoid large, repeated network calls. Cache locally with provenance.
```

## Required quality checks
- [ ] All output zone IDs unique; no empty geometries.
- [ ] Geometry validity is tested, not silently ignored.
- [ ] Area totals within chosen study boundary are documented.
- [ ] Non-geographic units for distance/area (meters and square meters).
- [ ] Missing or inferred `housing_units` explicitly labeled.
- [ ] Data timestamp, source URL, license retained in manifest.
- [ ] No claims of actual traffic counts from generic OSM roads.
