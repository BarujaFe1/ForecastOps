"""Predictive uncertainty: residual scale, intervals, conformal bands, scores."""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from app.services.backtest import FoldResult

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

def _pooled_oos_residuals(folds: list[FoldResult]) -> np.ndarray:
    """Signed out-of-sample residuals pooled across folds and horizon steps."""
    return np.concatenate([(f.actual - f.point_pred) for f in folds])


def conformal_band(
    folds: Sequence[FoldResult],
    levels: tuple[float, ...] = (0.1, 0.5, 0.9),
) -> tuple[list[np.ndarray], list[np.ndarray], list[np.ndarray]]:
    """CV+ style quantile band per fold.

    Calibration uses pooled signed out-of-sample residuals from the
    rolling-origin folds: lower = pred + Q_alpha(resid), upper =
    pred + Q_{1-alpha}(resid). Reusing the same folds for calibration is the
    known CV-appendix trade-off; documented in the method notes.

    Returns ``(lowers, mids, uppers)`` — one aligned array per fold each.
    """
    if not folds:
        raise ValueError("Need at least one fold to calibrate a band")
    levels = tuple(sorted(levels))
    if len(levels) < 2 or levels[0] >= 0.5 or levels[-1] <= 0.5:
        raise ValueError("levels must span below and above 0.5")
    resid = _pooled_oos_residuals(folds)
    q_lo = float(np.quantile(resid, levels[0]))
    q_hi = float(np.quantile(resid, levels[-1]))
    q_mid = float(np.quantile(resid, 0.5))

    lowers: list[np.ndarray] = []
    mids: list[np.ndarray] = []
    uppers: list[np.ndarray] = []
    for fold in folds:
        pred = fold.point_pred
        lowers.append(np.maximum(0.0, pred + q_lo))
        mids.append(np.maximum(0.0, pred + q_mid))
        uppers.append(np.maximum(0.0, pred + q_hi))
    return lowers, mids, uppers


def interval_coverage(
    fold: FoldResult, lower: np.ndarray, upper: np.ndarray
) -> float:
    """Share of out-of-sample actuals inside the interval."""
    actual = np.asarray(fold.actual, dtype=float)
    inside = (actual >= np.asarray(lower)) & (actual <= np.asarray(upper))
    return float(np.mean(inside))


def pinball_loss(actual: np.ndarray, quantile_pred: np.ndarray, tau: float) -> float:
    """Pinball (quantile) loss at level ``tau``; lower is better and 0 is perfect."""
    actual = np.asarray(actual, dtype=float)
    q = np.asarray(quantile_pred, dtype=float)
    diff = actual - q
    losses = np.maximum(tau * diff, (tau - 1.0) * diff)
    return float(np.mean(losses))
