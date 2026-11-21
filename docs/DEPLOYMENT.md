# DEPLOYMENT AND OPERATIONS GUIDE (FUTURE IMPLEMENTATION)

## Environments
- Local: Docker or venv Python + Node + synthetic fixtures + SQLite / file outputs.
- Integration: containerized API and worker + Redis + PostGIS, synthetic data loaded with migration/seeding.
- Demo: HTTPS frontend + secured FastAPI + queue worker + spatial database. Can use one small VM initially, with explicit compute/memory limits.

## Configuration concepts
```
DATABASE_URL=postgresql+psycopg://...  # set locally; never commit secrets
REDIS_URL=redis://...
CORS_ALLOWED_ORIGINS=https://your-frontend.example
MODEL_MAX_AGENTS=5000
MODEL_MAX_HORIZON_YEARS=10
RUN_MAX_SEEDS=30
```

Do not place real credentials in Markdown, examples, Git history or frontend bundles. Use `.env.example` in a future implementation repository with placeholders only.

## Release checklist
- [ ] Tests + lint + type checks in CI.
- [ ] Versioned DB migrations, stable dataset hash.
- [ ] Health endpoints and worker health.
- [ ] Request/worker quotas, timeout, errors and graceful cancel policy.
- [ ] Attribution and third-party license audit.
- [ ] Run manifests include parameters, source/date, model version and random seeds.
- [ ] Secrets stored in deployment environment/secret manager.
- [ ] Exports include assumptions and illustrative model notice.
- [ ] Known limitation statement on map and in report.

## Observability
Track queue wait, compute duration, agents, years, seeds, failure type, memory, results storage use. Do not log agent-level sensitive data. Flag unresolved jobs and alert on repeated failures.

## Demo reproducibility
Provide a `synthetic-v1` dataset generator and an example scenario with seed 42. Publish tested install instructions and a screenshot of the results generated *after* the product runs; don't include fabricated runtime metrics.
