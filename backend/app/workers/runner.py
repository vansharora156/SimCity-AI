"""
Background Worker and Job Management.
Executes paired simulations asynchronously off the main FastAPI request thread.
"""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import logging
from typing import Dict, List, Optional
import uuid

from backend.app.schemas.models import RunRequest, RunStatusResponse
from backend.app.services.scenario_service import ScenarioService

logger = logging.getLogger(__name__)


class JobManager:
    """Manages asynchronous simulation jobs using a thread pool executor."""

    def __init__(self, scenario_service: ScenarioService, max_workers: int = 3) -> None:
        self.scenario_service = scenario_service
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.jobs: Dict[str, RunStatusResponse] = {}

    def submit_job(self, request: RunRequest) -> RunStatusResponse:
        """Submit a simulation run job and return immediately with 202 status."""
        job_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()

        status_obj = RunStatusResponse(
            job_id=job_id,
            scenario_id=request.scenario_id,
            status="queued",
            progress_pct=0,
            status_url=f"/api/v1/runs/{job_id}",
            created_at=now,
        )
        self.jobs[job_id] = status_obj

        # Submit task to worker pool
        self.executor.submit(
            self._execute_job,
            job_id=job_id,
            request=request,
        )

        return status_obj

    def get_job_status(self, job_id: str) -> Optional[RunStatusResponse]:
        """Fetch live status of a job."""
        return self.jobs.get(job_id)

    def _execute_job(self, job_id: str, request: RunRequest) -> None:
        """Worker task executed in background thread."""
        logger.info(f"Starting simulation job {job_id} for scenario {request.scenario_id}")
        self.jobs[job_id].status = "running"
        self.jobs[job_id].progress_pct = 5

        def on_progress(pct: int) -> None:
            if job_id in self.jobs:
                self.jobs[job_id].progress_pct = pct

        try:
            self.scenario_service.run_paired_simulation(
                job_id=job_id,
                scenario_id=request.scenario_id,
                seeds=request.seeds,
                horizon_years=request.horizon_years,
                agent_count=request.agent_count,
                progress_callback=on_progress,
            )
            self.jobs[job_id].status = "completed"
            self.jobs[job_id].progress_pct = 100
            self.jobs[job_id].completed_at = datetime.now(timezone.utc).isoformat()
            logger.info(f"Successfully completed simulation job {job_id}")
        except Exception as e:
            logger.exception(f"Job {job_id} failed: {e}")
            self.jobs[job_id].status = "failed"
            self.jobs[job_id].error_message = str(e)
            self.jobs[job_id].completed_at = datetime.now(timezone.utc).isoformat()
