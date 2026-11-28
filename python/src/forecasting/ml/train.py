"""Backtest the forecasters on many series and report the leaderboard.

python -m forecasting.ml.train                                  # synthetic series
python -m forecasting.ml.train --source kaggle --download --data data/raw --series 20
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import numpy as np

from forecasting.ml.backtest import forecast_best
from forecasting.ml.data import generate_series


def main(argv: list[str] | None = None) -> dict[str, object]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=["synthetic", "kaggle"], default="synthetic")
    parser.add_argument("--data", type=Path, default=Path("data/raw"))
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--series", type=int, default=10)
    parser.add_argument("--rows", type=int, default=0, help="days of history to keep (0 = all)")
    parser.add_argument("--horizon", type=int, default=28)
    parser.add_argument("--metrics", type=Path, default=None)
    args = parser.parse_args(argv)
    if args.source == "kaggle":
        from forecasting.ml.store_item import load_series

        if args.download:  # pragma: no cover - network
            from forecasting.data_sources.kaggle import download

            download("demand-forecasting-kernels-only", args.data, competition=True)
        csv = next(iter(sorted(args.data.rglob("train.csv"))), None)
        if csv is None:
            raise FileNotFoundError(f"train.csv not found under {args.data}")
        series = {f"store{s}-item{i}": v for (s, i), v in load_series(csv, args.series).items()}
    else:
        series = {f"synthetic-{k}": generate_series(days=500, seed=k) for k in range(args.series)}
    wins: Counter[str] = Counter()
    scores: dict[str, list[float]] = {}
    for values in series.values():
        history = values[-args.rows :] if args.rows else values
        result = forecast_best(history, args.horizon)
        wins[result.best_model] += 1
        for r in result.leaderboard:
            scores.setdefault(r.model, []).append(r.mase)
    report: dict[str, object] = {
        "source": args.source,
        "series": len(series),
        "horizon_days": args.horizon,
        "mean_mase": {m: round(float(np.mean(v)), 4) for m, v in sorted(scores.items())},
        "wins": dict(wins),
    }
    text = json.dumps(report, indent=2)
    if args.metrics:
        args.metrics.write_text(text)
    print(text)
    return report


if __name__ == "__main__":
    main()
