# DEMONSTRATION, DELIVERABLES AND HANDOFF

## 5-minute demo narrative
1. Introduce the model as **illustrative**, not an official policy forecast.
2. Show synthetic zone map with population, housing capacity and rent proxies.
3. Draw selected industrial-zone polygon and rezone to residential with a construction lag.
4. Click simulate and explain deterministic seeds/paired baseline.
5. Move year slider and compare four metrics and affected zones.
6. Show an uncertainty band across repeated simulations and limitations panel.
7. Export CSV/GeoJSON and versioned manifest.

## Handoff folder (to create by Week 12)
```text
release/
  demo_scenario.json
  synthetic_dataset_manifest.json
  baseline_metrics.csv
  intervention_metrics.csv
  figures/
  validation_report.md
  installation_guide.md
  limitation_statement.md
```

## Evaluation checklist
- [ ] Simulation demonstrates emergent household behavior rather than only hard-coded chart changes.
- [ ] Clear separation between inputs, mechanism, outputs and validation.
- [ ] One reproducible example using specified seed and versions.
- [ ] No language that represents synthetic data as observed city facts.
- [ ] All borrowed geospatial data credited correctly.
- [ ] One known limitation openly discussed during demo.

## Future roadmap after delivery
Parcel-level capacity with observed zoning, richer employment agent layer, longer transit graph experiments, calibration against local historical indicators, uncertainty decomposition, performance tuning and participatory scenario review. Treat these as future research, not MVP promises.
