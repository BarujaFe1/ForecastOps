"""Golden scenarios G1/G2 + rolling-origin engine contract tests."""

from __future__ import annotations

from itertools import pairwise

import numpy as np
import pytest

from app.services.backtest import (
    FoldResult,
    rolling_origin_forecasts,
)


def _series(n: int = 140) -> np.ndarray:
    t = np.arange(n)
    rng = np.random.default_rng(7)
    return 20 + 5 * np.sin(2 * np.pi * t / 7) + rng.normal(0, 1, n)


def _spy_fit_predict(calls):
    def spy(history, model, horizon):
        calls.append(np.asarray(history))
        from app.services.models import fit_predict

        return fit_predict(history, model, horizon)

    return spy


def test_g1_rolling_origin_only_uses_past():
    """G1: every fold must fit strictly on data before its test window."""
    y = _series()
    horizon = 14
    folds = list(
        rolling_origin_forecasts(
            y,
            model="holt_winters",
            horizon=horizon,
            confidence=0.8,
            folds=4,
        )
    )
    assert len(folds) == 4

    # The spy sees both the main fit and residual-scale internals, so we cannot
    # pair calls 1:1 with folds. Instead prove: (a) each fold's main fit saw
    # exactly train_end_idx points; (b) nothing ever saw more than that.
    calls = []
    list(
        rolling_origin_forecasts(
            y,
            model="holt_winters",
            horizon=horizon,
            confidence=0.8,
            folds=4,
            fit_predict=_spy_fit_predict(calls),
        )
    )
    expected_train_ends = sorted(f.train_end_idx for f in folds)
    main_fit_sizes = sorted(
        size for size in {len(h) for h in calls} if size in expected_train_ends
    )
    assert main_fit_sizes == expected_train_ends
    max_train_end = max(f.train_end_idx for f in folds)
    assert all(len(h) <= max_train_end for h in calls)

    for fold in folds:
        assert len(fold.point_pred) == horizon
        assert np.array_equal(
            fold.actual, y[fold.train_end_idx : fold.train_end_idx + horizon]
        )


def test_g1_folds_are_disjoint_and_ordered():
    y = _series()
    folds = rolling_origin_forecasts(y, "naive", 14, 0.8, folds=4)
    windows = [(f.train_end_idx, f.train_end_idx + 14) for f in folds]
    ordered = sorted(windows)  # ascending by start
    for (_, end_prev), (start_next, _) in pairwise(ordered):
        assert end_prev <= start_next  # test windows never overlap


def test_engine_deterministic():
    y = _series()
    a = rolling_origin_forecasts(y, "moving_average", 14, 0.8, folds=3)
    b = rolling_origin_forecasts(y, "moving_average", 14, 0.8, folds=3)
    assert len(a) == len(b)
    for fa, fb in zip(a, b):
        assert np.array_equal(fa.point_pred, fb.point_pred)
        assert np.array_equal(fa.actual, fb.actual)


def test_short_series_returns_no_folds():
    with pytest.raises(ValueError):
        rolling_origin_forecasts(np.arange(30.0), "naive", 14, 0.8, folds=4)


def test_fold_result_shape():
    y = _series()
    folds = rolling_origin_forecasts(y, "seasonal_naive", 14, 0.8, folds=2)
    assert all(isinstance(f, FoldResult) for f in folds)
    for f in folds:
        assert f.lower.shape == (14,)
        assert f.upper.shape == (14,)
        assert np.all(f.lower <= f.upper)


def test_g2_baseline_registry_always_includes_naives():
    from app.services.models import MODEL_NAMES

    names = set(MODEL_NAMES)
    assert {"naive", "seasonal_naive"} <= names
