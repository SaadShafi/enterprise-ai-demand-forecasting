from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from forecasting.ml import train as train_mod
from forecasting.ml.data import generate_series
from forecasting.ml.store_item import load_series


def write_train_csv(folder: Path, days: int = 300) -> Path:
    dates = pd.date_range("2013-01-01", periods=days, freq="D")
    frames = []
    for store in (1, 2):
        for item in (1, 2):
            sales = generate_series(days=days, seed=store * 10 + item, base=20).round()
            frames.append(
                pd.DataFrame({"date": dates, "store": store, "item": item, "sales": sales})
            )
    df = pd.concat(frames).sample(frac=1.0, random_state=0)
    path = folder / "train.csv"
    df.to_csv(path, index=False)
    return path


def test_loader_orders_by_date(tmp_path: Path) -> None:
    series = load_series(write_train_csv(tmp_path), max_series=3)
    assert len(series) == 3
    assert all(len(v) == 300 for v in series.values())
    expected = generate_series(days=300, seed=11, base=20).round()
    assert np.allclose(series[(1, 1)], expected)


def test_cli_on_kaggle_schema(tmp_path: Path) -> None:
    write_train_csv(tmp_path)
    out = tmp_path / "metrics.json"
    report = train_mod.main(
        [
            "--source",
            "kaggle",
            "--data",
            str(tmp_path),
            "--series",
            "2",
            "--horizon",
            "14",
            "--metrics",
            str(out),
        ]
    )
    assert report["series"] == 2 and out.exists()
    assert sum(report["wins"].values()) == 2  # type: ignore[union-attr]


def test_cli_synthetic_and_missing(tmp_path: Path) -> None:
    assert train_mod.main(["--series", "1", "--horizon", "7", "--rows", "300"])["series"] == 1
    with pytest.raises(FileNotFoundError):
        train_mod.main(["--source", "kaggle", "--data", str(tmp_path)])
