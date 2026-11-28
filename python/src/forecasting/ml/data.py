"""Synthetic daily demand with trend, seasonality and promotions."""

from __future__ import annotations

import numpy as np


def generate_series(days: int = 730, seed: int = 3, base: float = 100.0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = np.arange(days)
    trend = base + 0.05 * t
    weekly = 12 * np.sin(2 * np.pi * t / 7) + 6 * (t % 7 >= 5)
    yearly = 15 * np.sin(2 * np.pi * t / 365.25)
    promo = (rng.random(days) < 0.05) * rng.uniform(20, 40, days)
    noise = rng.normal(0, 5, days)
    return np.asarray(np.maximum(trend + weekly + yearly + promo + noise, 0.0), dtype=float)
