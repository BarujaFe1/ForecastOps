"""Temporal backtesting: rolling-origin evaluation of forecast baselines."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

from app.models.schemas import BacktestMetric


def backtest_metric(
    y: np.ndarray,
    model: str,
    horizon: int,
    confidence: float,
    fit_predict: Callable,
    interval_fn: Callable,
    residual_scale_fn: Callable,
    folds: int = 4,
) -> BacktestMetric:
    """Walk-forward evaluation. Every fold trains strictly on the past and
    scores a future horizon; coverage is computed out-of-sample.
    Fit/interval/scale functions are injected so the protocol is testable
    with any model registry."""
    mae_list: list[float] = []
    mape_list: list[float] = []
    rmse_list: list[float] = []
    cover_list: list[float] = []

    min_train = max(56, horizon * 2)
    if len(y) < min_train + horizon:
        folds = 1

    for fold in range(folds):
        end = len(y) - fold * horizon
        start_test = end - horizon
        if start_test < min_train:
            break
        train = y[:start_test]
        actual = y[start_test:end]
        pred = fit_predict(train, model, horizon)
        resid_std = residual_scale_fn(train, model)
        lo, hi = interval_fn(pred, max(resid_std, 1e-6), confidence)

        err = actual - pred
        mae_list.append(float(np.mean(np.abs(err))))
        denom = np.where(np.abs(actual) < 1e-6, 1.0, np.abs(actual))
        mape_list.append(float(np.mean(np.abs(err) / denom) * 100))
        rmse_list.append(float(np.sqrt(np.mean(err**2))))
        cover_list.append(float(np.mean((actual >= lo) & (actual <= hi))))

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
