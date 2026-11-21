# RESEARCH / ACADEMIC EVALUATION PLAN

## Suggested project title
**SimCity AI: An Explainable Agent-Based Urban Zoning Scenario Simulator using Open Geospatial Data**

## Main hypothesis (illustrative)
Under stated behavioral assumptions, increases in residential capacity may lower housing scarcity pressure, while transit accessibility improvements may alter household location choices and modeled commuting outcomes. Direction and size are **conditional on parameters**.

## Experiments
1. `E0`: synthetic baseline, no intervention, 10 years, 10–30 seeds.
2. `E1`: rezone selected cells and increase housing units with a lag.
3. `E2`: improve transit link costs with an opening year.
4. `E3`: both policies; inspect nonadditive interactions.
5. `E4`: sensitivity sweep (rent alpha, move rates, preference weights, job growth, lag).
6. `E5`: optional held-out historical comparison when real data permit.

## Report requirements
- Model purpose and intended audience; affected geography, baseline date, data age.
- Detailed variables/equations and mechanisms (not just libraries used).
- Inputs, privacy and licensing; assumptions and proxy justification.
- Figures: choropleth map + yearly charts + uncertainty bands + sensitivity heatmap.
- Evidence: invariant test results, reproducibility, computational performance and (if possible) backtesting.
- Threats to validity: omitted market interactions, land-use enforcement, price data gaps, selection bias, simulated trajectories vs measured reality.
- Ethics: disproportionate social impacts, uncertainty, no decision automation.

## Baselines for comparison
Use a **no-agent static comparator** as a benchmark for modeling value: e.g., a simple capacity-only projection with documented assumptions. Compare on stability, ability to capture behavior and, if observed data exist, forecast error. An ABM is not automatically more accurate than a static model.

## Presentation story (10 slides)
1. Problem and why scenario exploration matters
2. Objective and minimum scope
3. Open data + synthetic sources
4. System architecture
5. Agents, mechanisms and feedback
6. Policy editor / UX
7. Scenario 1 rezoning results
8. Scenario 2 transit results
9. Sensitivity, model limitations and ethics
10. Future work and demo/Q&A
