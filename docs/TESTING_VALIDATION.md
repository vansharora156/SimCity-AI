# VALIDATION, TESTS AND SCIENTIFIC CLAIMS

## Test pyramid
**Unit:** agent relocation, rent update, utility score, zoning intersection, housing capacity, CRS handling.  
**Integration:** scenario save, background run lifecycle, result schema, worker error and retry.  
**End-to-end:** edit polygon → run → visual baseline comparison → export.  
**Experiments:** seeded repeats, parameter sweep, counterfactual consistency.

## Required invariant tests
- [ ] No zone's occupied housing units exceed its housing capacity.
- [ ] Every agent is assigned a valid zone or explicit unassigned status.
- [ ] Negative rents/commutes/jobs/housing inventory rejected or bounded.
- [ ] Same seed/params/data/model yields byte-identical normalized results (or specified tolerance for floats).
- [ ] No-change policy is identical to baseline with matched seed.
- [ ] Policy applied in year `y` has no effect before `y + lag`.
- [ ] Output row count exactly 11 years for 0..10.
- [ ] Spatial API output conforms to GeoJSON and declared CRS.

## Baseline evaluation
Run 10–30 matched seeds. Summarize paired changes and distribution, not just a single colorful chart. Perform one-at-a-time parameter sweeps for moving probability, rent adjustment, job growth, housing expansion, transit effect and agent count.

## Validation hierarchy
1. **Software correctness:** tests and invariants pass.
2. **Face validity:** direction and ranges plausible to domain experts; can be wrong.
3. **Calibration:** estimate parameters on observed baseline statistics.
4. **Historical backtesting:** initialize on a prior date, compare with later held-out data.
5. **External validation:** another place or time period; identify domain shift.

A synthetic simulation can legitimately pass stages 1–2 but **not** claim stages 3–5.

## Acceptance artifacts
`tests/test_model_invariants.py`, `tests/test_seed_reproducibility.py`, `tests/test_policy_timing.py`, `tests/test_api.py`, `experiments/sensitivity.ipynb` or Python scripts, `experiments/validation_report.md`, run manifest.

## Performance gates
Measure wall time and max memory at 200, 1,000 and 5,000 agents, 10 years, including 1/10/30 seeds. Set target only after initial runs; record environment and timings; distinguish queue wait from computation.

## Research and ethics cautions
A “gentrification” score based only on modeled rent is inadequate. Use transparent affordability and displacement **proxies**, and state missing mechanisms (property law, market power, discrimination, public housing, informal economy, policy enforcement). Always document uncertainty and avoid any claim about named or identifiable neighborhoods without defensible evidence.
