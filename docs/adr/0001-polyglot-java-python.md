# ADR 0001: Java for the enterprise service, Python for models

**Status:** Accepted

## Context

Demand and Sales Forecasting needs both state-of-the-art ML tooling and enterprise-grade integration,
security and operability.

## Decision

Python owns training, evaluation and inference (Prophet, LightGBM with lag features, N-BEATS / TFT, Backtesting framework).
Java owns the public API, security, workflows and integration (Spring Batch job that triggers forecasts, Reporting API for published forecasts).
They communicate over a versioned HTTP contract (`POST /v1/predict`) and, where
streaming is needed, Kafka events with a schema registry. Lead language for this project:
**Python**.

## Consequences

- Each side uses its strongest ecosystem; no logic is written twice.
- The contract must be versioned and tested on both sides.
- Two build toolchains in CI (Gradle and uv).
