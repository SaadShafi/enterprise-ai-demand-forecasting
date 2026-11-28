# Demand and Sales Forecasting

[![Java CI](https://github.com/SaadShafi/enterprise-ai-demand-forecasting/actions/workflows/java-ci.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-demand-forecasting/actions/workflows/java-ci.yml) [![Python CI](https://github.com/SaadShafi/enterprise-ai-demand-forecasting/actions/workflows/python-ci.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-demand-forecasting/actions/workflows/python-ci.yml) [![CodeQL](https://github.com/SaadShafi/enterprise-ai-demand-forecasting/actions/workflows/codeql.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-demand-forecasting/actions/workflows/codeql.yml) ![License](https://img.shields.io/badge/license-Apache--2.0-blue) ![Java](https://img.shields.io/badge/Java-21-orange) ![Python](https://img.shields.io/badge/Python-3.12-blue)

> **Project 3 of 16** in [**Enterprise AI Lab**](https://github.com/SaadShafi/enterprise-ai-lab): open-source, production-grade AI in Java + Python.
> Category: **Machine Learning** - Lead language: **Python**

Statistical, gradient-boosting and deep forecasters compared side by side, published through a scheduled enterprise reporting API.

## What's implemented

- **Synthetic retail demand generator** (`ml/data.py`): trend, weekly and yearly seasonality, promotions and noise, for any number of series
- **Three forecasters behind one Strategy interface** (`ml/forecasters.py`):
  - Seasonal naive (the benchmark every model must beat)
  - Holt-Winters additive exponential smoothing, with parameters tuned by grid search
  - Gradient boosting on lag and calendar features with recursive multi-step forecasting
- **Rolling-origin backtesting** (`ml/backtest.py`): sMAPE and MASE across several folds. The best model is chosen per series (champion selection)
- **Prediction intervals** from backtest residual quantiles
- **Java inventory planning**: safety stock, reorder point and order quantity from the forecast, its uncertainty, lead time and service level

## API

| Method | Path | Service | Purpose |
| --- | --- | --- | --- |
| POST | `/v1/forecasts` | Python | Backtest all models on a history and return the best model's forecast with an 80% interval |
| POST | `/api/v1/forecasts/reorder-plan` | Java | Reorder point and order quantity from a forecast |
- **Real data from Kaggle**: a loader for the Store Item Demand Forecasting Challenge (`ml/store_item.py`) that backtests all models on many store-item series and reports the leaderboard and win counts

## Train on real Kaggle data

**Run it in the browser:** the public Kaggle notebook [Which Forecaster Wins? Store-Item Demand Backtest](https://www.kaggle.com/code/saadshafi/which-forecaster-wins-store-item-demand-backtest) trains on the real data with this
repository's code and shows the results. Its source is in the `notebooks/` folder.

The tests and demos use built-in synthetic data, so everything runs offline. To train on the
real Kaggle competition (open its page once and accept the rules so the API may download it) [`demand-forecasting-kernels-only`](https://www.kaggle.com/competitions/demand-forecasting-kernels-only):

**In GitHub Actions (no setup on your machine)**
1. On kaggle.com open **Settings, API, Create New Token** (downloads `kaggle.json`).
2. In this repository open **Settings, Secrets and variables, Actions** and add `KAGGLE_USERNAME`
   and `KAGGLE_KEY` from that file.
3. Open **Actions, Train on Kaggle data, Run workflow**. Metrics appear in the run summary and the
   trained model is attached as an artifact.

**Locally**
```bash
cd python
uv sync --group data            # installs the Kaggle client
uv run python -m forecasting.ml.train --source kaggle --download --data data/raw --series 20 --metrics metrics.json
```


## Architecture

```mermaid
flowchart LR
    client["Client / upstream system"] -->|HTTPS + OAuth2 JWT| api
    subgraph java["Java 21 - Spring Boot (hexagonal)"]
        api["REST adapter<br/>/api/v1/forecasts"] --> uc["Use case<br/>ForecastService"]
        uc --> policy["RiskPolicy<br/>(domain)"]
        uc --> audit["Audit adapter<br/>(masked)"]
        uc --> mlc["ML client adapter<br/>circuit breaker"]
    end
    subgraph py["Python 3.12 - FastAPI (clean architecture)"]
        ep["/v1/predict<br/>service token"] --> svc["PredictionService"] --> strat["ModelStrategy<br/>baseline, then trained model"]
    end
    mlc -->|REST, X-Service-Token| ep
```

| | Java (enterprise) | Python (AI) |
| --- | --- | --- |
| Role | Spring Batch job that triggers forecasts<br/>Reporting API for published forecasts | Prophet, LightGBM with lag features, N-BEATS / TFT<br/>Backtesting framework |
| Framework | Spring Boot 3, Java 21 | FastAPI, Python 3.12 |
| Architecture | Hexagonal (ports and adapters), enforced by ArchUnit | Clean architecture |

**Target stack:** Darts / Nixtla, PyTorch, MLflow, Airflow / Prefect, PostgreSQL / TimescaleDB

**Design patterns:** Strategy (forecaster), Template Method (backtesting), Pipeline, Repository

**System design:** Orchestrated batch DAG: ingest -> features -> train -> backtest -> publish; forecasts versioned per run.

**Big data:** Optional: Spark or Ray for parallel training over ~30k series (M5).

## Quick start

```bash
git clone https://github.com/SaadShafi/enterprise-ai-demand-forecasting.git && cd enterprise-ai-demand-forecasting

# Python model service
cd python && uv sync && uv run pytest
ML_ENVIRONMENT=dev uv run uvicorn forecasting.main:app --reload   # http://localhost:8000/docs

# Java enterprise service (new terminal)
cd java && ./gradlew test bootRun                                  # http://localhost:8080

# Or the whole stack
cp .env.example .env && docker compose up --build
```

## Security

Security is a prerequisite here, not an afterthought:

- OAuth2/OIDC JWT with the `ai.analyze` scope, deny-by-default authorisation
- Validation at every boundary, request size limits, no internal errors leaked
- Service-to-service token (constant-time check); the service refuses to start without secrets outside dev
- Fail-safe circuit breaker: a model outage routes cases to manual review, never auto-approves
- Masked identifiers in the audit trail; non-root, minimal container images
- CodeQL, Dependabot, dependency review and pip-audit on every change

Project focus: Data lineage; Reproducible, versioned runs.
See the [threat model](docs/security/threat-model.md) and [SECURITY.md](SECURITY.md).

## Tutorial

A step-by-step tutorial lives in [`docs/`](docs/index.md) (MkDocs Material):
[setup](docs/tutorial/01-setup.md) - [architecture](docs/tutorial/02-architecture.md) -
[Python service](docs/tutorial/03-python-model-service.md) - [Java service](docs/tutorial/04-java-service.md) -
[security](docs/tutorial/05-security.md) - [deploy and extend](docs/tutorial/06-deploy-and-extend.md)

```bash
pip install mkdocs-material && mkdocs serve   # http://localhost:8000
```

## Repository layout

```text
java/      Spring Boot service (domain, application, adapter, config)
python/    FastAPI model service (domain, application, adapters)
docs/      Tutorial, system design, ADRs, threat model, model card
.github/   CI (Java, Python, CodeQL, docs, dependency review), Dependabot, templates
```

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

[Apache License 2.0](LICENSE). Built by [Muhammad Saad Shafi](https://saadshafi.com) as part of [Enterprise AI Lab](https://github.com/SaadShafi/enterprise-ai-lab).
