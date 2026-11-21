# GITHUB ISSUES / SPRINT BACKLOG

Copy each task to your issue tracker. `P0` = essential.

| ID | P | Estimate | Depends on | Task | Completion evidence |
|---|---|---|---|---|---|
| SIM-001 | P0 | S | – | Write synthetic GeoJSON fixture | JSON valid, 36 zones |
| SIM-002 | P0 | S | 001 | Define Pydantic scenario contracts | schema tests |
| SIM-003 | P0 | M | 001 | Projected CRS + zone processing | area tests |
| SIM-004 | P0 | M | 001 | Build household generator | fixed seed snapshot |
| SIM-005 | P0 | L | 004 | Mesa baseline model | 11 metric rows |
| SIM-006 | P0 | L | 005 | Housing search/capacity | invariant tests |
| SIM-007 | P0 | M | 006 | Market rent feedback | parameter tests |
| SIM-008 | P0 | M | 003,007 | Polygon rezoning policies | affected-zone tests |
| SIM-009 | P0 | M | 008 | Baseline-policy paired run | no-op identical |
| SIM-010 | P0 | M | 009 | FastAPI scenarios endpoints | API integration tests |
| SIM-011 | P0 | M | 010 | Async run worker | API nonblocking |
| SIM-012 | P0 | M | 011 | Results storage/export | manifests + CSV |
| SIM-013 | P0 | L | 010 | React map and zone layers | UI screenshot |
| SIM-014 | P0 | L | 013 | Terra Draw zoning editor | GeoJSON POST verified |
| SIM-015 | P0 | M | 012,014 | Run/status and slider | E2E demo |
| SIM-016 | P0 | M | 015 | Baseline charts and delta | correct units |
| SIM-017 | P0 | M | 016 | Model/assumptions UI | disclaimer visible |
| SIM-018 | P1 | M | 003,009 | Network travel-cost update | commute test |
| SIM-019 | P1 | L | 016 | Multi-seed uncertainty analysis | report artifact |
| SIM-020 | P1 | L | 003,019 | Real-area OSM pilot | provenance report |
| SIM-021 | P0 | M | 017 | CI/tests/documentation | green clean install |
| SIM-022 | P0 | M | 021 | Deploy and record demo | reproducibility checklist |

Sizes: `S` (half–1 day), `M` (1–2 days), `L` (3–5 days). Estimates are planning placeholders, not promises.

## First sprint (Week 1)
- [ ] SIM-001 — 6×6 synthetic city with 3 land uses and housing capacities
- [ ] SIM-002 — policy and run request schema
- [ ] SIM-004 — fixed-seed synthetic households
- [ ] Write 4 metric definitions with units
- [ ] Log baseline assumptions and data attribution
