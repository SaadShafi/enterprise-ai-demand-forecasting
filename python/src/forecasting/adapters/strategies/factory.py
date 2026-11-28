"""Chooses the model strategy served by /v1/predict."""

from forecasting.adapters.strategies.baseline import BaselineStrategy
from forecasting.domain.ports import ModelStrategy


def build_strategy() -> ModelStrategy:
    return BaselineStrategy()
