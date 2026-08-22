"""Forecast model registry: transparent baselines fitted on NumPy only."""

from __future__ import annotations

from typing import Literal

import numpy as np

ModelName = Literal["naive", "seasonal_naive", "moving_average", "holt_winters"]
MODEL_NAMES: tuple[ModelName, ...] = (
    "naive",
    "seasonal_naive",
    "moving_average",
    "holt_winters",
)

MIN_HISTORY = 14


def fit_predict(history: np.ndarray, model: ModelName, horizon: int) -> np.ndarray:
    history = np.asarray(history, dtype=float)
    if len(history) < MIN_HISTORY:
        raise ValueError("Need at least 14 history points")

    if model == "naive":
        return np.repeat(history[-1], horizon)

    if model == "seasonal_naive":
        season = 7
        # Same weekday from the last full season: y[-7], y[-6], ..., y[-1], then repeat.
        out = [float(history[-(season - (h % season))]) for h in range(horizon)]
        return np.asarray(out, dtype=float)

    if model == "moving_average":
        window = min(14, len(history))
        level = float(np.mean(history[-window:]))
        return np.repeat(level, horizon)

    return _holt_winters_additive(history, horizon, season=7)


def _holt_winters_additive(
    history: np.ndarray,
    horizon: int,
    season: int = 7,
    alpha: float = 0.3,
    beta: float = 0.1,
    gamma: float = 0.2,
) -> np.ndarray:
    y = np.asarray(history, dtype=float)
    n = len(y)
    if n < season * 2:
        window = min(14, n)
        return np.repeat(float(np.mean(y[-window:])), horizon)

    level = float(np.mean(y[:season]))
    trend = float((np.mean(y[season : 2 * season]) - np.mean(y[:season])) / season)
    seasonals = list(y[:season] - level)

    for t in range(n):
        value = y[t]
        seasonal = seasonals[t % season]
        last_level = level
        level = alpha * (value - seasonal) + (1 - alpha) * (level + trend)
        trend = beta * (level - last_level) + (1 - beta) * trend
        seasonals[t % season] = gamma * (value - level) + (1 - gamma) * seasonal

    out = [
        level + h * trend + seasonals[(n + h - 1) % season]
        for h in range(1, horizon + 1)
    ]
    return np.maximum(0.0, np.asarray(out, dtype=float))
