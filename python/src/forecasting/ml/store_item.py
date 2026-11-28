"""Loader for the Kaggle Store Item Demand Forecasting Challenge (train.csv)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


def load_series(csv: Path, max_series: int = 20) -> dict[tuple[int, int], np.ndarray]:
    """Return daily sales per (store, item), ordered by date, for the first ``max_series`` pairs."""
    df = pd.read_csv(csv, usecols=["date", "store", "item", "sales"], parse_dates=["date"])
    df = df.sort_values("date")
    series: dict[tuple[int, int], np.ndarray] = {}
    for (store, item), group in df.groupby(["store", "item"], sort=True):
        series[(int(store), int(item))] = group["sales"].to_numpy(dtype=float)
        if max_series and len(series) >= max_series:
            break
    return series
