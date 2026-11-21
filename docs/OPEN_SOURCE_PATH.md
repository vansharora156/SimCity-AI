# OPEN-SOURCE-FIRST TECHNOLOGY PATH

## Choices

| Requirement | Open-first choice | Optional alternative |
|---|---|---|
| Geospatial ingest | GeoPandas + OSMnx | GIS desktop workflows |
| Maps | MapLibre GL JS | Mapbox GL JS + appropriate account/license |
| Polygon edits | Terra Draw | other drawing libraries |
| Road graph | OSMnx + NetworkX | specialized traffic engine after MVP |
| ABM | Mesa stable 3.x | custom vectorized simulation when proven necessary |
| Backend | FastAPI + worker | alternative ASGI service |
| Spatial DB | PostgreSQL/PostGIS | local GeoJSON + SQLite for demo |
| Visualization | D3.js | lightweight chart library for speed |
| CI | GitHub Actions or other public CI | local scripts |

## Roadmaps
**Path A — fastest working demo:** Synthetic city → Mesa → FastAPI → React/MapLibre → charts → tests.

**Path B — open real-world geometry:** Path A + OSMnx small study area → GeoPandas cleaning → aggregated population inputs → data provenance → uncertainty and calibration.

**Path C — research/authority pilot:** Path B + official zoning data + observed rent/commute indicators + backtesting + stakeholder evaluation. Only Path C begins supporting careful *empirical* interpretation, and accuracy is still not guaranteed.

## Cost awareness
Open source packages do not guarantee free hosting. OSM's public tile and API services have separate fair-use rules; don't design a high-traffic production deployment around unlimited requests to free community servers. Cache downloaded data responsibly and procure permissible tile hosting as needed.

## End-user language
Prefer “explore possible scenarios under stated assumptions” over “AI predicts exactly what happens in 2036”.
