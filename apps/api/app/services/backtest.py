"""Temporal backtesting: rolling-origin evaluation of forecast baselines."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from app.models.schemas import BacktestMetric
from app.services.models import fit_predict as default_fit_predict
from app.services.uncertainty import normal_interval as default_interval


@dataclass(frozen=True)
class FoldResult:
    """Artifacts of one rolling-origin fold, all computed out-of-sample."""

    fold_id: int
    train_end_idx: int  # exclusive end of training window == start of test window
    point_pred: np.ndarray
    actual: np.ndarray
    lower: np.ndarray
    upper: np.ndarray


def rolling_origin_forecasts(
    y: np.ndarray,
    model: str,
    horizon: int,
    confidence: float,
    folds: int = 4,
    min_train: int = 56,
    fit_predict: Callable | None = None,
) -> list[FoldResult]:
    """Generate walk-forward folds. Fold k trains on ``y[:end_k]`` and scores the
    next ``horizon`` points; later folds test earlier windows. Only past data is
    ever visible to ``fit_predict``."""
    fit_predict = fit_predict or default_fit_predict
    y = np.asarray(y, dtype=float)
    if len(y) < min_train + horizon:
        raise ValueError(
            f"Series too short for rolling origin: need >= {min_train + horizon}, got {len(y)}"
        )

    results: list[FoldResult] = []
    for fold_id in range(folds):
        end = len(y) - fold_id * horizon
        train_end_idx = end - horizon
        if train_end_idx < min_train:
            break
        pred = fit_predict(y[:train_end_idx], model, horizon)
        actual = y[train_end_idx:end]
        lower, upper = default_interval(pred, _fold_residual_scale(y[:train_end_idx], model, fit_predict), confidence)
        results.append(
            FoldResult(
                fold_id=fold_id,
                train_end_idx=train_end_idx,
                point_pred=np.asarray(pred, dtype=float),
                actual=actual.copy(),
                lower=np.asarray(lower, dtype=float),
                upper=np.asarray(upper, dtype=float),
            )
        )
    return results


def _fold_residual_scale(train: np.ndarray, model: str, fit_predict: Callable) -> float:
    from app.services.uncertainty import residual_std

    return residual_std(train, fit_predict=fit_predict, model=model)


def backtest_metric(
    y: np.ndarray,
    model: str,
    horizon: int,
    confidence: float,
    fit_predict: Callable | None = None,
    interval_fn: Callable | None = None,
    residual_scale_fn: Callable | None = None,
    folds: int = 4,
) -> BacktestMetric:
    """Aggregate accuracy/coverage over rolling-origin folds (out-of-sample).

    Delegates fold generation to ``rolling_origin_forecasts`` so the protocol
    has a single implementation. Injection hooks preserved for tests."""
    fit_predict = fit_predict or default_fit_predict
    interval_fn = interval_fn or default_interval

    mae_list: list[float] = []
    mape_list: list[float] = []
    rmse_list: list[float] = []
    cover_list: list[float] = []

    min_train = max(56, horizon * 2)
    try:
        fold_results = rolling_origin_forecasts(
            y, model, horizon, confidence, folds=folds, min_train=min_train,
            fit_predict=fit_predict,
        )
    except ValueError:
        return BacktestMetric(
            model=model, mae=0.0, mape=0.0, rmse=0.0, coverage=0.0, folds=0
        )

    for fold in fold_results:
        resid_std = (
            residual_scale_fn(y[: fold.train_end_idx], model)
            if residual_scale_fn
            else _fold_residual_scale(y[: fold.train_end_idx], model, fit_predict)
        )
        lo, hi = interval_fn(fold.point_pred, max(resid_std, 1e-6), confidence)

        err = fold.actual - fold.point_pred
        mae_list.append(float(np.mean(np.abs(err))))
        denom = np.where(np.abs(fold.actual) < 1e-6, 1.0, np.abs(fold.actual))
        mape_list.append(float(np.mean(np.abs(err) / denom) * 100))
        rmse_list.append(float(np.sqrt(np.mean(err**2))))
        cover_list.append(float(np.mean((fold.actual >= lo) & (fold.actual <= hi))))

    if not mae_list:
        return BacktestMetric(
            model=model, mae=0.0, mape=0.0, rmse=0.0, coverage=0.0, folds=0
        )

    return BacktestMetric(
        model=model,
        mae=round(float(np.mean(mae_list)), 3),
        mape=round(float(np.mean(mape_list)), 3),
        rmse=round(float(np.mean(rmse_list)), 3),
        coverage=round(float(np.mean(cover_list)), 3),
        folds=len(mae_list),
    )
