# RISK REGISTER

| Risk | Likelihood | Impact | Mitigation / fallback |
|---|---|---|---|
| Missing or stale zoning data | High | High | Use synthetic zoning, clearly label it; seek authority open datasets |
| City-specific housing rents unavailable | High | High | Calibrate broad proxies only; don't claim parcel-level prices |
| OSM roads incomplete | Medium | Medium | Check road coverage; map missing segments; use synthetic network if needed |
| Random agent results unstable | Medium | High | Fixed seeds + 10–30 repetitions + paired comparisons |
| Too-slow 5,000 agent simulation | Medium | Medium | Benchmark 200/1,000 first; vectorize zone updates; move to worker |
| Zoning geometry invalid | Medium | Medium | Validate GeoJSON and polygon intersections; reject invalid rings |
| Gentrification misuse / stigma | Medium | High | Report a housing affordability pressure **proxy**; discuss ethical limits |
| Data license/tiles policy | Medium | High | Attribution, source manifest, check redistribution conditions |
| Historical calibration unavailable | High | High | Keep demo in scenario exploration mode; disclose all assumptions |
| Over-scoped release | High | High | Enforce P0 MVP, postpone advanced modules |

## Decision gate
Do not publish numeric predictions of actual neighborhood rent or actual displacement for policy use until longitudinal observational data, documented model evaluation and stakeholder review are available.
