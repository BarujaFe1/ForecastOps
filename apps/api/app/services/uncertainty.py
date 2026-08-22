"""Predictive uncertainty helpers: residual scale and interval construction."""

from __future__ import annotations

import math

import numpy as np

Z_TABLE = {0.5: 0.674, 0.8: 1.282, 0.9: 1.645, 0.95: 1.96}
DEFAULT_Z = 1.282


def z_value(confidence: float) -> float:
    return Z_TABLE.get(round(confidence, 2), DEFAULT_Z)


def normal_interval(
    point: np.ndarray, residual_std: float, confidence: float
) -> tuple[np.ndarray, np.ndarray]:
    """Symmetric interval from a residual scale, widening with sqrt(horizon)."""
    z = z_value(confidence)
    steps = np.arange(1, len(point) + 1)
    width = z * residual_std * np.sqrt(steps)
    lower = np.maximum(0.0, point - width)
    upper = point + width
    return lower, upper


def residual_std(
    history: np.ndarray,
    fit_predict,
    model: str,
) -> float:
    """Out-of-sample residual scale using rolling forecasts on a holdout tail.

    ``fit_predict`` is injected to keep this module free of model-registry
    imports (uncertainty must stay usable with any point-forecast function).
    """
    y = np.asarray(history, dtype=float)
    if len(y) < 28:
        return float(np.std(y) * 0.2 + 1.0)

    holdout = min(28, len(y) // 4)
    train = y[:-holdout]
    actual = y[-holdout:]
    pred = fit_predict(train, model, holdout)
    resid = actual - pred
    std = float(np.std(resid, ddof=1)) if len(resid) > 1 else float(np.std(resid))
    if not math.isfinite(std) or std <= 0:
        return float(np.std(y) * 0.15 + 1.0)
    return std
