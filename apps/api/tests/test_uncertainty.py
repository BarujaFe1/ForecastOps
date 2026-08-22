"""Uncertainty module tests: quantile bands, coverage and pinball loss (G3)."""

from __future__ import annotations

import numpy as np
import pytest

from app.services.backtest import FoldResult, rolling_origin_forecasts
from app.services.uncertainty import (
    conformal_band,
    interval_coverage,
    pinball_loss,
)


def _series(n: int = 140, seed: int = 7) -> np.ndarray:
    t = np.arange(n)
    rng = np.random.default_rng(seed)
    return 20 + 5 * np.sin(2 * np.pi * t / 7) + rng.normal(0, 1, n)


def _folds():
    return rolling_origin_forecasts(_series(), "moving_average", 14, 0.8, folds=4)


def _fake_fold(actual, pred):
    n = len(actual)
    return FoldResult(
        fold_id=0,
        train_end_idx=n,
        point_pred=np.asarray(pred, dtype=float),
        actual=np.asarray(actual, dtype=float),
        lower=np.asarray(pred),
        upper=np.asarray(pred),
    )


def test_pinball_exact_values():
    # Overprediction at tau=0.9 costs little; underprediction costs a lot.
    assert pinball_loss(np.array([10.0]), np.array([12.0]), 0.9) == pytest.approx(2 * 0.1)
    assert pinball_loss(np.array([10.0]), np.array([8.0]), 0.9) == pytest.approx(2 * 0.9)
    assert pinball_loss(np.array([10.0]), np.array([10.0]), 0.9) == pytest.approx(0.0)


def test_pinball_higher_tau_penalizes_underprediction_more():
    y = np.array([100.0])
    under = pinball_loss(y, np.array([80.0]), 0.9)
    over = pinball_loss(y, np.array([120.0]), 0.9)
    assert under > over


def test_conformal_band_quantile_monotonicity():
    folds = _folds()
    lo_band, mid, hi_band = conformal_band(folds, levels=(0.1, 0.5, 0.9))
    first_fold = folds[0]
    lo0, mid0, hi0 = lo_band[0], mid[0], hi_band[0]
    assert np.all(lo0 <= mid0)
    assert np.all(mid0 <= hi0)
    assert lo0.shape == first_fold.point_pred.shape


def test_conformal_band_deterministic():
    folds = _folds()
    a = conformal_band(folds)
    b = conformal_band(folds)
    for arr_a, arr_b in zip(a, b):
        assert np.array_equal(arr_a, arr_b)


def test_g3_coverage_uses_out_of_sample_actuals():
    """Coverage must be computed against fold.actual (OOS), not training data."""
    pred = np.full(4, 10.0)
    inside = _fake_fold([9.0, 10.0, 11.0, 12.0], pred)
    cov_full = interval_coverage(inside, pred - 3.0, pred + 3.0)
    cov_none = interval_coverage(inside, pred - 0.5, pred + 0.5)
    assert cov_full == pytest.approx(1.0)
    assert cov_none == pytest.approx(0.25)

    # A fold whose actuals differ must produce different coverage — proves the
    # function reads the passed-in actuals rather than anything cached/global.
    outside = _fake_fold([50.0, 50.0, 50.0, 50.0], pred)
    assert interval_coverage(outside, pred - 3.0, pred + 3.0) == 0.0


def test_g3_engine_folds_coverage_is_oos():
    folds = _folds()
    lo_bands, _, hi_bands = conformal_band(folds)
    coverages = [
        interval_coverage(fold, lo, hi) for fold, lo, hi in zip(folds, lo_bands, hi_bands)
    ]
    mean_cov = float(np.mean(coverages))
    assert 0.0 <= mean_cov <= 1.0
    # ~80% nominal band on synthetic noise should land in a sane range,
    # but never fabricate perfection or zero on this fixture.
    assert 0.3 < mean_cov < 1.0
