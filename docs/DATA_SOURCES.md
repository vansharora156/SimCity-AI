# DATA SOURCES, LICENSES AND OPEN-DATA STRATEGY

## Default strategy
**Stage A:** synthetic city (known ground truth for unit/invariant tests).  
**Stage B:** optional real small study area using open street/building data.  
**Stage C:** attach observed population, economic and housing data only when data coverage, date and license have been verified.

| Data | Candidate source | Typical fields | Caveat |
|---|---|---|---|
| Roads and geometry | OpenStreetMap via OSMnx | lines, road types, topology, travel proxies | Missing links/speeds, not an official traffic model |
| Building footprints | OSM via OSMnx | polygons, type, area | Buildings are not verified housing units |
| POIs/jobs proxy | OSM amenities / land-use tags | shops, schools, offices | POIs ≠ actual workplace counts |
| Basic population and households (India) | Census of India | town/ward demographic counts where accessible | Historic 2011 observations; check current coverage |
| Government open data (India) | data.gov.in (OGD) | variable datasets and APIs | Validate each dataset's time, geography and license |
| City zoning / development plans | Municipal / planning authority open releases | actual land-use zones | Often in PDFs, incomplete or restrictive |
| Rent and house prices | city open datasets if truly accessible | rent distributions, price indexes | Usually incomplete, biased or not openly available |
| Boundaries | local authorities / authoritative open boundary source | study area and wards | Check licensing and spatial accuracy |

## Source links
- https://data.gov.in/ — Government of India Open Government Data portal.
- https://censusindia.gov.in/census.website/en/data — Census of India portal / tables and API.
- https://osmnx.readthedocs.io/en/stable/ — OSM street networks, building and POI extraction.
- https://www.openstreetmap.org/copyright — OSM attribution/ODbL information.
- https://geopandas.org/en/stable/ — GeoPandas I/O and projection help.

## Example data collection plan (a city is **not** assumed)
1. Choose one city and a compact ~2–5 km study area. Record exact geometry.
2. Download/capture roads, buildings and public transport POIs via OSMnx, once, into `data/raw/osm/` with retrieval timestamp.
3. Identify a matching official population geographic unit; don't pretend town totals can be apportioned to individual blocks exactly.
4. Create a synthetic starting population matching **available aggregated constraints** (or label fully synthetic).
5. Join observations to zones using explicit weights/assumptions; record where synthetic extrapolation occurs.
6. Save provenance: source URL, retrieval date, original file name/hash, license, coverage, time period, transformations.

## Data dictionary (minimum)
- `zones`: `zone_id`, `geometry`, `land_use`, `housing_units`, `jobs_capacity`, `accessibility_index`, `baseline_rent_monthly`, `source_quality`.
- `roads`: `road_id`, `u`, `v`, `geometry`, `length_m`, `nominal_speed_kph`, `travel_cost_min`, `source`.
- `agents`: synthetic household fields (`household_size`, `annual_income`, `home_zone_id`, `work_zone_id`, `tenure`, `commute_mode`).

## Open-data compliance
Use map/tile attribution; OSM derivatives may have ODbL obligations. Verify whether any **tiles** are allowed for production use under their separate service terms; open map *software* does not mean unlimited free hosted tiles. Do not redistribute government, commercial or OSM datasets without checking their terms. Never store actual private household microdata for the demo.
