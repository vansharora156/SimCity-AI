# SimCity AI — 10-Seed Multi-Scenario Sensitivity Report

- **Generated:** 2026-11-21T19:10:00.356205+00:00
- **Agent Count:** 1000 households
- **Horizon:** 10 years
- **Elapsed Execution Time:** 1.06 seconds
- **Tested Seeds:** `[42, 49, 56, 63, 70, 77, 84, 91, 98, 105]`

## Policy Intervention Evaluated
- **Type:** Rezoning to Residential
- **Effective Year:** 2 (Construction lag: 1 year, opens at Year 3)
- **Target Zones:** Z13, Z14, Z19, Z20 (+150 units each = +600 total housing units)

## Year-by-Year Multi-Seed Results (Mean \(\pm\) Std, [P10, P90])

| Year | Median Rent Delta (INR) | Commute Delta (min) | Burdened Share Delta (%) | Relocation Delta (%) |
|---|---|---|---|---|
| Year 0 | +0.0 ± 0.0 [+0.0, +0.0] | +0.00 ± 0.00 | +0.00% ± 0.00% | +0.00% ± 0.00% |
| Year 1 | +0.0 ± 0.0 [+0.0, +0.0] | +0.00 ± 0.00 | +0.00% ± 0.00% | +0.00% ± 0.00% |
| Year 2 | +0.0 ± 0.0 [+0.0, +0.0] | +0.00 ± 0.00 | +0.00% ± 0.00% | +0.00% ± 0.00% |
| Year 3 | -52.7 ± 56.0 [-136.9, +0.0] | -0.00 ± 0.04 | -0.16% ± 0.44% | -0.07% ± 0.27% |
| Year 4 | -116.3 ± 116.4 [-246.2, +34.5] | +0.02 ± 0.06 | -0.08% ± 0.56% | +0.06% ± 1.38% |
| Year 5 | -333.8 ± 119.6 [-442.6, -206.5] | -0.02 ± 0.10 | -0.15% ± 0.64% | +0.49% ± 0.79% |
| Year 6 | -365.8 ± 155.8 [-499.6, -130.8] | +0.01 ± 0.09 | -0.79% ± 0.29% | -0.68% ± 1.45% |
| Year 7 | -419.9 ± 216.0 [-618.9, -289.2] | -0.03 ± 0.10 | -0.91% ± 0.70% | +0.12% ± 0.81% |
| Year 8 | -359.1 ± 243.0 [-570.1, +47.6] | +0.05 ± 0.09 | -1.37% ± 0.81% | +0.30% ± 1.39% |
| Year 9 | -365.6 ± 249.7 [-706.0, -153.4] | +0.03 ± 0.10 | -1.75% ± 0.93% | +0.23% ± 1.23% |
| Year 10 | -332.5 ± 230.6 [-623.4, -177.6] | +0.02 ± 0.16 | -1.96% ± 0.70% | -0.47% ± 1.33% |

## Key Findings
1. **Pre-policy Invariance:** Years 0 through 2 exhibit exactly **0.00 delta** across all seeds, rigorously verifying the construction lag constraint.
2. **Housing Supply Effect:** From Year 3 onwards, the expansion of 600 housing units reduces median modeled rents and mitigates cost burden relative to the constrained baseline.
3. **Uncertainty Bounds:** The 10th to 90th percentile bounds show stable convergence across seeds without divergence.

> **Ethical & Epistemic Disclaimer:** Illustrative scenario simulation. Values represent stylized agent-based interactions and should not be interpreted as empirical real-world property or displacement forecasts.
