# SimCity AI — Agent-Based Zoning Simulator

**Deliverable:** a practical, open-data-first, 12-week project execution pack (planning documents, not a finished application).  
**Version:** v0.1 planning baseline · **Prepared:** 2026-11-19.

## Start here

1. Read [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) and [`docs/12_WEEK_SCHEDULE.md`](docs/12_WEEK_SCHEDULE.md) to understand scope and sequencing.
2. Implement or run the demonstration with the synthetic city or the real Delhi OpenStreetMap dataset.
3. Track progress using [`docs/SPRINT_BACKLOG.md`](docs/SPRINT_BACKLOG.md).

## One-line MVP definition

A user edits a polygon on a city map, runs a **reproducible 10-year, 1,000-agent simulation**, and compares baseline versus policy outcomes for population, median modeled rent, mean commute and affordability-pressure risk with uncertainty across seeds.

## V1 (must have)

- Synthetic city + optional real road/building layers for one small study area
- Residential/commercial/industrial zoning editor; simple transport improvement scenario
- Household agent budgets, workplaces, household sizes, relocation; lightweight business/job sites
- Constraints on housing capacity and availability
- Yearly outputs, baseline comparisons, map overlays and export
- Deterministic seeds, input validation, tests, provenance and model limitation disclosure

## Not in V1

- Verified parcel-level prediction of real property prices or displacement
- Citywide dynamic traffic assignment or individual vehicle microsimulation
- Full subway engineering, developer economics, RL/LLM-driven thousands of agents
- Personalized housing suggestions about identifiable residents

## Suggested stack

| Layer | Choice | Why |
|---|---|---|
| Simulation | Python 3.12 + Mesa stable 3.x | ABM with model/agents and data collection |
| Spatial | GeoPandas + Shapely + OSMnx + NetworkX | Open geography and network calculations |
| API | FastAPI + Pydantic | Validated scenario and run endpoints |
| Job execution | RQ/Celery + Redis (later), process worker for MVP | CPU-bound runs off request thread |
| Data | PostgreSQL + PostGIS, or SQLite + GeoJSON for local demo | Spatial storage when needed |
| Web | React + TypeScript + Vite | UI implementation |
| Map | MapLibre GL JS + Terra Draw | Open map rendering and polygon editing |
| Charts | D3 (or simpler charts for MVP) | Temporal comparisons |
| Tests | pytest, Vitest, Playwright | Model, API, UI |

**Project-wide conventions:** use GeoJSON EPSG:4326 at the API boundary; a locally appropriate projected CRS for distance/area calculations; record scenario, model version, calibration version, data version and RNG seed for each run.

## Suggested repository layout (to create during implementation)

```text
simcity-ai/
├── docs/                    # Architecture and specifications
├── backend/
│   ├── app/{api,schemas,services,workers}/
│   ├── simulation/{agents,model,markets,metrics}/
│   ├── spatial/{ingest,clean,networks}/
│   └── tests/
├── frontend/
│   ├── src/{pages,components,features,map,api,charts}/
│   └── tests/
├── data/{raw,interim,processed,synthetic}/
├── experiments/{calibration,sensitivity,results}/
├── infra/
└── .github/workflows/
```

## Quick Start — Running the Project

### 1. Launch with One Command (Windows)
Double-click `run_dev.bat` or run:
```powershell
.\run_dev.ps1
```
This automatically starts:
- **FastAPI Backend:** http://localhost:8000 (Interactive OpenAPI docs at http://localhost:8000/docs)
- **Vite React UI:** http://localhost:5173

### 2. Run All Verification Gates
```powershell
python verify_all.py
```
This executes:
1. Pytest suite across 16 geospatial, simulation, policy, and API tests
2. 10-seed paired sensitivity experiment
3. Frontend TypeScript & production bundle build

---

## What was built
