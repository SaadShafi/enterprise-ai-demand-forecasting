"""Forecasting endpoints."""

from __future__ import annotations

import math

import numpy as np
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator

from forecasting.ml.backtest import forecast_best


class ForecastIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    history: list[float] = Field(min_length=60, max_length=5_000)
    horizon: int = Field(ge=1, le=90)
    season: int = Field(default=7, ge=2, le=365)

    @field_validator("history")
    @classmethod
    def finite_non_negative(cls, values: list[float]) -> list[float]:
        if any(not math.isfinite(v) or v < 0 for v in values):
            raise ValueError("history must contain finite, non-negative values")
        return values


class ModelScore(BaseModel):
    model: str
    smape: float
    mase: float


class ForecastOut(BaseModel):
    best_model: str
    forecast: list[float]
    lower_80: list[float]
    upper_80: list[float]
    leaderboard: list[ModelScore]


def build_router() -> APIRouter:
    router = APIRouter(prefix="/v1")

    @router.post("/forecasts", response_model=ForecastOut)
    def forecast(body: ForecastIn) -> ForecastOut:
        try:
            result = forecast_best(np.array(body.history), body.horizon, body.season)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return ForecastOut(
            best_model=result.best_model,
            forecast=[round(max(v, 0.0), 3) for v in result.forecast],
            lower_80=[round(max(v, 0.0), 3) for v in result.lower],
            upper_80=[round(max(v, 0.0), 3) for v in result.upper],
            leaderboard=[
                ModelScore(model=r.model, smape=round(r.smape, 3), mase=round(r.mase, 3))
                for r in result.leaderboard
            ],
        )

    return router
