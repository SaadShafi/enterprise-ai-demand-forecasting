# Demand and Sales Forecasting

**Project 3 of 16 in [Enterprise AI Lab](https://github.com/SaadShafi/enterprise-ai-lab)** - Machine Learning - lead language: **Python**

Statistical, gradient-boosting and deep forecasters compared side by side, published through a scheduled enterprise reporting API.

## What you will build

**Java**

- Spring Batch job that triggers forecasts
- Reporting API for published forecasts

**Python**

- Prophet, LightGBM with lag features, N-BEATS / TFT
- Backtesting framework

## Architecture at a glance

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

Start with the [tutorial](tutorial/01-setup.md).
