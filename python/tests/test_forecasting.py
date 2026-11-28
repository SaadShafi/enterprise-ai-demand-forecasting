import numpy as np
import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from forecasting.adapters.api.app import create_app
from forecasting.config import Settings
from forecasting.ml.backtest import backtest, forecast_best, mase, smape
from forecasting.ml.data import generate_series
from forecasting.ml.forecasters import GradientBoostingForecaster, HoltWinters, SeasonalNaive

TOKEN = "f" * 40


def test_metrics() -> None:
    a = np.array([10.0, 20.0])
    assert smape(a, a) == 0.0
    assert smape(np.zeros(2), np.zeros(2)) == 0.0
    assert mase(a, a, np.arange(20, dtype=float), 7) == 0.0


def test_seasonal_naive_repeats_last_season() -> None:
    model = SeasonalNaive(7).fit(np.arange(14, dtype=float))
    assert list(model.predict(8)) == [7, 8, 9, 10, 11, 12, 13, 7]
    with pytest.raises(ValueError):
        SeasonalNaive(7).fit(np.arange(3, dtype=float))


def test_models_beat_naive_on_seasonal_trend() -> None:
    series = generate_series(days=400)
    naive = backtest(series, lambda: SeasonalNaive(7), horizon=14)
    hw = backtest(series, lambda: HoltWinters(7), horizon=14)
    gb = backtest(series, lambda: GradientBoostingForecaster(7), horizon=14)
    assert min(hw.mase, gb.mase) < naive.mase


def test_forecast_best_returns_intervals() -> None:
    series = generate_series(days=300)
    result = forecast_best(series, horizon=10)
    assert len(result.forecast) == 10
    assert np.all(result.lower <= result.forecast)
    assert np.all(result.forecast <= result.upper)
    assert result.best_model == result.leaderboard[0].model


def test_short_series_rejected() -> None:
    with pytest.raises(ValueError):
        backtest(np.ones(20), lambda: SeasonalNaive(7), horizon=14)
    with pytest.raises(ValueError):
        HoltWinters(7).fit(np.ones(5))
    with pytest.raises(ValueError):
        GradientBoostingForecaster(7).fit(np.ones(30))


def test_api() -> None:
    client = TestClient(create_app(Settings(environment="test", service_token=SecretStr(TOKEN))))
    body = {"history": [round(float(v), 2) for v in generate_series(days=200)], "horizon": 7}
    response = client.post("/v1/forecasts", json=body, headers={"X-Service-Token": TOKEN})
    assert response.status_code == 200
    assert len(response.json()["forecast"]) == 7
    bad = client.post(
        "/v1/forecasts",
        json={"history": [1.0] * 60 + [-1.0], "horizon": 7},
        headers={"X-Service-Token": TOKEN},
    )
    assert bad.status_code == 422
    short = client.post(
        "/v1/forecasts",
        json={"history": [1.0] * 60, "horizon": 30},
        headers={"X-Service-Token": TOKEN},
    )
    assert short.status_code == 422
