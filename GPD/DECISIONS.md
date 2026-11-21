# DECISIONS — Architecture Decision Records

## ADR-001: Synthetic before real city
**Choice:** Start with a small constructed city and documented assumptions.  
**Reason:** Real land-use and rent microdata vary in availability; isolates model bugs from imperfect data.  
**Revisit:** When first end-to-end demo is stable.

## ADR-002: MapLibre + Terra Draw as default
**Choice:** Open mapping UI (can swap to Mapbox if desired).  
**Reason:** Avoids unnecessary map vendor costs/credentials; polygon editing supported. Tile services still have license and usage policies.  
**Revisit:** If a specific visualization requires Mapbox.

## ADR-003: Mesa stable 3.x; no arbitrary LLM per agent
**Choice:** Statistical/rule-based agents initially; typed params; stable Mesa interfaces.  
**Reason:** Thousands of LLM calls are expensive, slow and make behavior hard to calibrate.  
**Revisit:** Agent policy extensions after sensitivity/calibration.

## ADR-004: Annual ticks with accessibility proxies
**Choice:** 10 yearly steps; network based travel time (fixed speed/penalties), no microscopic traffic flow.  
**Reason:** Clear MVP, interpretable limitations.  
**Revisit:** Add network congestion feedback only after a valid baseline.

## ADR-005: CPU-bound work in separate process
**Choice:** queue/worker when runs become nontrivial; do not use request thread for 5,000-agent jobs.  
**Reason:** Availability and cancellation; API remains responsive.

## Open decisions
- [ ] Which pilot geography and authority-provided data are available?
- [ ] Will the first demo use only synthetic zones or also real OSM geometry?
- [ ] Initial housing market parameters and observed calibration targets?
- [ ] Queue choice (RQ vs Celery) and database choice for deployment?
- [ ] Final requirements of the intended evaluation/college deliverable?
