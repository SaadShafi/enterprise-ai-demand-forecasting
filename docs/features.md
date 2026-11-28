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
