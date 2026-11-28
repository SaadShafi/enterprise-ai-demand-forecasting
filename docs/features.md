# Features and API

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
