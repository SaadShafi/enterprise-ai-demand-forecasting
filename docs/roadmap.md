# Next steps: Demand and Sales Forecasting

The core of this project is implemented and tested (see [Features and API](features.md)).
These are the production upgrades planned next:

- [ ] Train on the full public dataset (M5 Forecasting (Walmart), Rossmann Store Sales) and publish metrics in the model card
- [ ] Target architecture at scale: Orchestrated batch DAG: ingest -> features -> train -> backtest -> publish; forecasts versioned per run.
- [ ] Observability: OpenTelemetry traces, Grafana dashboards, load-test results
- [ ] Hardening: rate limiting, signed model artifacts, SBOM and signed releases
- [ ] Demo video and a hosted live demo

## Target stack

- Darts / Nixtla
- PyTorch
- MLflow
- Airflow / Prefect
- PostgreSQL / TimescaleDB
