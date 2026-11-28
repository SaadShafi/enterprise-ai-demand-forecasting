"""Rolling-origin backtesting and champion selection."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from forecasting.ml.forecasters import Forecaster, all_forecasters


def smape(actual: np.ndarray, forecast: np.ndarray) -> float:
    denom = np.abs(actual) + np.abs(forecast)
    mask = denom > 0
    return (
        float(200 * np.mean(np.abs(actual - forecast)[mask] / denom[mask])) if mask.any() else 0.0
    )


def mase(actual: np.ndarray, forecast: np.ndarray, train: np.ndarray, season: int) -> float:
    scale = np.mean(np.abs(train[season:] - train[:-season]))
    return float(np.mean(np.abs(actual - forecast)) / scale) if scale > 0 else float("inf")


@dataclass
class BacktestResult:
    model: str
    smape: float
    mase: float
    residuals: np.ndarray


def backtest(
    series: np.ndarray,
    factory: Callable[[], Forecaster],
    horizon: int,
    folds: int = 3,
    season: int = 7,
) -> BacktestResult:
    if len(series) < horizon * (folds + 1) + 4 * season:
        raise ValueError("series too short for the requested backtest")
    errors_s, errors_m, residuals = [], [], []
    name = factory().name
    for k in range(folds, 0, -1):
        cut = len(series) - k * horizon
        train, test = series[:cut], series[cut : cut + horizon]
        forecast = factory().fit(train).predict(horizon)
        errors_s.append(smape(test, forecast))
        errors_m.append(mase(test, forecast, train, season))
        residuals.append(test - forecast)
    return BacktestResult(
        name, float(np.mean(errors_s)), float(np.mean(errors_m)), np.concatenate(residuals)
    )


def _factory(cls: type, season: int) -> Callable[[], Forecaster]:
    def make() -> Forecaster:
        instance: Forecaster = cls(season)
        return instance

    return make


@dataclass
class ForecastResult:
    best_model: str
    forecast: np.ndarray
    lower: np.ndarray
    upper: np.ndarray
    leaderboard: list[BacktestResult]


def forecast_best(
    series: np.ndarray, horizon: int, season: int = 7, folds: int = 3
) -> ForecastResult:
    results = []
    factories: dict[str, Callable[[], Forecaster]] = {}
    for proto in all_forecasters(season):
        factories[proto.name] = _factory(type(proto), season)
        results.append(backtest(series, factories[proto.name], horizon, folds, season))
    results.sort(key=lambda r: r.mase)
    best = results[0]
    forecast = factories[best.model]().fit(series).predict(horizon)
    low_q, high_q = np.quantile(best.residuals, [0.1, 0.9])
    return ForecastResult(best.model, forecast, forecast + low_q, forecast + high_q, results)
