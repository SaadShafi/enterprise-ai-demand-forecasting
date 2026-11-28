"""Forecasting strategies sharing one interface (Strategy pattern)."""

from __future__ import annotations

import itertools
from typing import Protocol

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor


class Forecaster(Protocol):
    name: str

    def fit(self, history: np.ndarray) -> Forecaster: ...

    def predict(self, horizon: int) -> np.ndarray: ...


class SeasonalNaive:
    name = "seasonal_naive"

    def __init__(self, season: int = 7) -> None:
        self.season = season
        self._last = np.zeros(season)

    def fit(self, history: np.ndarray) -> SeasonalNaive:
        if len(history) < self.season:
            raise ValueError("history shorter than one season")
        self._last = history[-self.season :].copy()
        return self

    def predict(self, horizon: int) -> np.ndarray:
        return np.resize(self._last, horizon)


class HoltWinters:
    """Additive triple exponential smoothing with a small grid search over parameters."""

    name = "holt_winters"
    GRID = (0.1, 0.3, 0.5)

    def __init__(self, season: int = 7) -> None:
        self.season = season
        self._state: tuple[float, float, np.ndarray] = (0.0, 0.0, np.zeros(season))

    @staticmethod
    def _run(
        y: np.ndarray, m: int, alpha: float, beta: float, gamma: float
    ) -> tuple[float, float, np.ndarray, float]:
        level = float(y[:m].mean())
        trend = float((y[m : 2 * m].mean() - y[:m].mean()) / m) if len(y) >= 2 * m else 0.0
        seasonal = y[:m] - level
        sse = 0.0
        for i in range(m, len(y)):
            s = seasonal[i % m]
            forecast = level + trend + s
            sse += (y[i] - forecast) ** 2
            new_level = alpha * (y[i] - s) + (1 - alpha) * (level + trend)
            trend = beta * (new_level - level) + (1 - beta) * trend
            seasonal[i % m] = gamma * (y[i] - new_level) + (1 - gamma) * s
            level = new_level
        return level, trend, seasonal, sse

    def fit(self, history: np.ndarray) -> HoltWinters:
        m = self.season
        if len(history) < 2 * m:
            raise ValueError("Holt-Winters needs at least two seasons of history")
        best: tuple[float, float, np.ndarray, float] | None = None
        self._offset = len(history)
        for a, b, g in itertools.product(self.GRID, (0.01, 0.05), self.GRID):
            result = self._run(history.astype(float), m, a, b, g)
            if best is None or result[3] < best[3]:
                best = result
        if best is None:
            raise RuntimeError("parameter search produced no candidate")
        self._state = (best[0], best[1], best[2])
        return self

    def predict(self, horizon: int) -> np.ndarray:
        level, trend, seasonal = self._state
        m = self.season
        return np.array(
            [level + (h + 1) * trend + seasonal[(self._offset + h) % m] for h in range(horizon)]
        )


class GradientBoostingForecaster:
    """Lag/calendar features with a gradient-boosting regressor, forecasting recursively."""

    name = "gradient_boosting"
    LAGS = (1, 2, 3, 7, 14, 28)

    def __init__(self, season: int = 7, seed: int = 0) -> None:
        self.season = season
        self._model = HistGradientBoostingRegressor(max_iter=200, random_state=seed)
        self._history = np.zeros(0)

    def _features(self, y: np.ndarray, t: int) -> list[float]:
        lags = [y[t - lag] for lag in self.LAGS]
        window = y[t - 7 : t]
        return [*lags, float(window.mean()), float(window.std()), float(t % self.season)]

    def fit(self, history: np.ndarray) -> GradientBoostingForecaster:
        start = max(self.LAGS)
        if len(history) <= start + 10:
            raise ValueError("not enough history for lag features")
        x = [self._features(history, t) for t in range(start, len(history))]
        self._model.fit(np.array(x), history[start:])
        self._history = history.astype(float).copy()
        return self

    def predict(self, horizon: int) -> np.ndarray:
        y = self._history.copy()
        out = []
        for _ in range(horizon):
            value = float(self._model.predict(np.array([self._features(y, len(y))]))[0])
            out.append(value)
            y = np.append(y, value)
        return np.array(out)


def all_forecasters(season: int = 7) -> list[Forecaster]:
    return [SeasonalNaive(season), HoltWinters(season), GradientBoostingForecaster(season)]
