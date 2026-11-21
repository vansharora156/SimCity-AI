"""
SimCity AI - Master Verification Suite.
Runs all verification gates across Phase 1 through Phase 8:
- Geospatial CRS & Geometry checks
- Mesa 3.x Simulation & Invariants
- Policy Counterfactuals & Pre-policy Invariance
- FastAPI Endpoints & Job Worker
- 10-Seed Sensitivity Experiment
"""

import subprocess
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def run_gate(name: str, cmd: list) -> bool:
    print(f"\n[{name}] Running: {' '.join(cmd)}")
    start = time.time()
    res = subprocess.run(cmd, cwd=BASE_DIR, capture_output=True, text=True)
    duration = time.time() - start

    if res.returncode == 0:
        print(f"[{name}] PASSED in {duration:.2f}s")
        return True
    else:
        print(f"[{name}] FAILED in {duration:.2f}s")
        print(res.stdout)
        print(res.stderr)
        return False


def main():
    print("=================================================================")
    print("  SIMCITY AI — FULL SYSTEM VERIFICATION GATES (PHASES 1 - 8)")
    print("=================================================================")

    gates = [
        ("Pytest Backend Suite", [sys.executable, "-m", "pytest", "backend/tests", "-v"]),
        ("10-Seed Sensitivity Experiment", [sys.executable, "experiments/sensitivity/run_sensitivity.py"]),
        ("Frontend Production Build", ["npm.cmd", "run", "build"]),
    ]

    results = []
    # Test 1 & 2 in SimCity_AI
    results.append(run_gate("Pytest Backend Suite", [sys.executable, "-m", "pytest", "backend/tests", "-v"]))
    results.append(run_gate("10-Seed Sensitivity Experiment", [sys.executable, "experiments/sensitivity/run_sensitivity.py"]))

    # Test 3 in SimCity_AI/frontend
    print(f"\n[Frontend Build] Running: npm run build")
    start = time.time()
    fe_res = subprocess.run(["npm.cmd", "run", "build"], cwd=BASE_DIR / "frontend", capture_output=True, text=True)
    fe_dur = time.time() - start
    if fe_res.returncode == 0:
        print(f"[Frontend Build] PASSED in {fe_dur:.2f}s")
        results.append(True)
    else:
        print(f"[Frontend Build] FAILED in {fe_dur:.2f}s\n" + fe_res.stderr)
        results.append(False)

    print("\n=================================================================")
    if all(results):
        print("  ALL VERIFICATION GATES PASSED! SimCity AI is ready.")
    else:
        print("  SOME GATES FAILED. Review logs above.")
    print("=================================================================")


if __name__ == "__main__":
    main()
