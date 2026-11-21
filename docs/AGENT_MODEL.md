# AGENT-BASED MODEL SPECIFICATION (MESA)

## Unit of simulation
One **synthetic household agent**, not an identifiable person. A household has an income and housing budget, lives in one zone, and may have a workplace in another. 1,000 households ≠ 1,000 people.

## Household agent attributes
```text
agent_id, household_size, annual_income, max_monthly_housing_budget,
home_zone_id, work_zone_id, tenure, employed,
commute_mode, housing_preference, move_propensity, seed_stream
```

## Environment state (by zone)
`zone_id`, allowed land use, `housing_units_total`, `housing_units_occupied`, `median_modeled_rent`, jobs capacity, access score, zone-center network travel times.

## Annual simulation tick: explicit order
1. Apply any policy whose `effective_year` and construction lag have elapsed.
2. Update housing inventory and job capacity (if business module enabled).
3. Update prices based on *last* year's measured scarcity and bounded adjustments.
4. Determine which households search, using RNG and cost burden.
5. Score **eligible** destinations; reject zones with zero vacancy or outside budget.
6. Resolve competing applications with a deterministic seeded lottery.
7. Move accepted households; update occupancy **atomically**.
8. Reassign jobs/commute estimates, if enabled; compute metrics.
9. Append one yearly snapshot (including policy effects, migrations and housing status).

## Household relocation score (illustrative)
For household `h` and candidate zone `z`:

`utility(h,z) = w_a*access(z) - w_r*rent(z)/income_monthly(h) - w_c*commute_minutes(h,z) + w_p*preference(h,z) + epsilon(h,z)`

`P(z|h)` = softmax over **feasible** candidates, not all map cells. A household can choose **stay**. All weights and income-to-rent ratios must be unit-aware; standardize inputs or normalize to interpretable scales. Missing employment/income should be represented explicitly.

## Housing market feedback (illustrative)
`scarcity_z = clamp((demand_z - vacant_units_z) / max(1, total_units_z), -1, 1)`  
`rent_z(t+1) = clamp(rent_z(t) * (1 + alpha*scarcity_z), floor_z, ceiling_z)`

This is a simple feedback loop, not a validated housing price econometric model. Calibrate `alpha`, units, and bounds before real policy claims.

## Transit policy model
Tag a set of allowed graph edges or corridor zones. At or after opening year, change **generalized travel cost** (time+penalty), not literal physical railway speeds. Recompute cached shortest-path cost matrix; do not imply that this models engineering, ridership or congestion correctly.

## Mesa design sketch
```python
import mesa

class HouseholdAgent(mesa.Agent):
    def __init__(self, model, household_size, annual_income, home_zone):
        super().__init__(model)
        self.household_size = household_size
        self.annual_income = annual_income
        self.home_zone = home_zone

class CityModel(mesa.Model):
    def __init__(self, seed=42, **params):
        super().__init__(seed=seed)
        self.year = 0
        # initialize fixed environment + agents using self.random

    def step(self):
        # phase methods called in a deterministic order
        self.year += 1
```

API specifics may change across Mesa versions; use stable release docs and pin to a tested version after implementation.

## Invariants
- Occupied units ≤ available units in every zone.
- No negative rent, time, population, job capacity or housing unit counts.
- Every household has exactly one home zone or an explicitly modeled unassigned state.
- Only policies scheduled by this year can affect that year.
- The *same seed* and identical parameters produce identical outputs.
- Population accounting reconciles moves, departures and arrivals.

## Performance
Precompute zone-zone travel matrix; batch zone metrics; avoid routing per household for every destination every year. Profile actual time and memory at 200, 1,000 then 5,000 agents; do not guess throughput.
