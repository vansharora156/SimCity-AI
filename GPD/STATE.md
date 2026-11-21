# STATE — Live project checkpoint

> **Status:** Fully Implemented and Verified (2026-11-22).

## Current milestone
- Milestone: `v0.1 synthetic MVP` (Completed)
- Verification gates:
  - Phase 1 (Foundation): Passed (36 zones, scenario schema, 4 core metrics).
  - Phase 2 (Geospatial): Passed (EPSG:4326 + EPSG:3857 metric area calculations, network travel times, polygon intersections).
  - Phase 3 (Mesa ABM): Passed (Deterministic Mesa 3.5.2 HouseholdAgent, housing market feedback, invariant tests pass).
  - Phase 4 (Policy counterfactuals): Passed (Pre-policy invariance, construction lag invariance, capacity updates).
  - Phase 5 (FastAPI & jobs): Passed (Pydantic contracts, nonblocking background worker, polling, CSV/JSON export).
  - Phase 6 (React frontend): Passed (Vite + React 19 + Tailwind CSS, 6x6 interactive grid map, 10-year scrub slider, paired comparison charts, KPI cards, zone inspector, assumptions modal).
  - Phase 7 (Multi-seed sensitivity): Passed (10-seed paired simulation, empirical report in `experiments/sensitivity/SENSITIVITY_REPORT.md`).
  - Phase 8 (Verification & scripts): Passed (`verify_all.py`, `run_dev.bat`, `run_dev.ps1`).

## Working agreement evidence
- **Changed files:**
  - `backend/spatial/synthetic_city.py`, `backend/spatial/geometry_ops.py`
  - `backend/simulation/agents/household.py`, `backend/simulation/markets/housing.py`, `backend/simulation/model/city_model.py`, `backend/simulation/metrics/collector.py`
  - `backend/app/schemas/models.py`, `backend/app/services/scenario_service.py`, `backend/app/workers/runner.py`, `backend/app/api/endpoints.py`, `backend/app/main.py`
  - `backend/tests/test_geospatial.py`, `backend/tests/test_simulation.py`, `backend/tests/test_policy.py`, `backend/tests/test_api.py`
  - `frontend/` (React + TypeScript + Vite + Tailwind CSS)
  - `experiments/sensitivity/run_sensitivity.py`, `SENSITIVITY_REPORT.md`
  - `verify_all.py`, `run_dev.bat`, `run_dev.ps1`
- **Tests run:** 16 pytest tests passing (100%), 10-seed experiment script passing (100%), Vite build passing (100%).
- **Measured runtime:** Full verification suite executes in under 12 seconds.

## Milestone tracking
- [x] v0.1 foundation / geodata / baseline / scenario / API / UI
- [x] v0.2 sensitivity / multi-seed uncertainty / deployment scripts
