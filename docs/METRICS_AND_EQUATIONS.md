# METRICS, DEFINITIONS AND EQUATIONS

All metrics below are **simulated scenario outputs** until calibrated. Use the same unit and definition in backend, API, charts and exports.

| Metric | Definition | Unit |
|---|---|---|
| Zone population | Sum of `household_size` of all households living in zone | persons |
| Mean commute | Mean modeled one-way household commuter network cost, among employed households | minutes |
| Modeled median rent | Median per-unit simulated rent across occupied units/agents; specify weighting | currency per month |
| Housing cost burden | `rent_paid / (annual_income/12)` for households with valid positive income | share |
| Cost-burdened share | % households with burden over configurable threshold (example 0.30) | % households |
| Relocation proxy | Share households that change home zone during year | % households/year |
| Affordability pressure | Composite e.g. cost burden + scarcity; document normalization | index 0–100 |
| Displacement risk proxy | Synthetic share who must search due to affordability AND cannot find feasible housing; **not actual displacement** | % households |

## Paired policy comparisons
For seed `s`, year `t` and metric `M`:
`delta_s(t) = M(policy, s, t) - M(baseline, s, t)`.

Report mean paired delta and a percentile interval across ≥10 seeds (ideally 30 for final evaluation). Explain that variation across RNG seeds captures simulation variability, **not all model uncertainty**.

## Invariance / tests
- A scenario with **no changes** must match its own baseline under identical seed.
- A one-year construction delay should have **no** before-opening impact.
- Adding vacant units must not instantaneously create residents if births/migration are disabled.
- A transport cost reduction should not increase travel cost on the **same unchanged path**, though overall averages may vary due to relocation.
- In a closed-population simulation, total persons remain constant unless household births/deaths are explicitly modeled.

## Visualization notes
Use line charts with axes units, year 0..10, baseline and intervention. Add bands across seeds. Map colors should communicate metric direction/units and have an accessible legend. Avoid a single “gentrification score” without definitions and ethical context.
