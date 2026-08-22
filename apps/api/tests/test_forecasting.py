"""Unit tests for forecasting baselines and evaluation helpers."""

from __future__ import annotations

import numpy as np
import pytest

from app.models.schemas import ForecastRequest, ScenarioRequest
from app.services.forecasting import (
    MODEL_NAMES,
    compare_models,
    run_forecast,
    run_scenario,
)
from app.services.models import fit_predict as _fit_predict
from app.services.uncertainty import residual_std


def _residual_std(history, model):
    return residual_std(history, fit_predict=_fit_predict, model=model)



def test_naive_repeats_last_value():
    history = np.arange(1, 31, dtype=float)
    pred = _fit_predict(history, "naive", 5)
    assert pred.shape == (5,)
    assert np.allclose(pred, history[-1])


def test_seasonal_naive_weekly_cycle():
    history = np.tile(np.arange(1, 8, dtype=float), 6)  # 42 points
    pred = _fit_predict(history, "seasonal_naive", 7)
    assert np.allclose(pred, history[-7:])


def test_holt_winters_non_negative():
    rng = np.random.default_rng(0)
    history = 20 + np.sin(np.linspace(0, 8, 90)) * 5 + rng.normal(0, 1, 90)
    pred = _fit_predict(history, "holt_winters", 14)
    assert pred.shape == (14,)
    assert np.all(pred >= 0)


def test_residual_std_positive():
    history = np.linspace(10, 40, 120) + np.sin(np.linspace(0, 20, 120))
    std = _residual_std(history, "moving_average")
    assert std > 0
    assert np.isfinite(std)


def test_run_forecast_interval_ordering():
    result = run_forecast(
        ForecastRequest(model="holt_winters", horizon_days=14, confidence_level=0.8)
    )
    assert len(result.forecast) == 14
    for point in result.forecast:
        assert point.yhat_lower <= point.yhat <= point.yhat_upper


def test_compare_models_returns_all_baselines():
    rows = compare_models("units_sold")
    assert {row.model for row in rows} == set(MODEL_NAMES)
    assert all(row.folds >= 1 for row in rows)


def test_scenario_shock_increases_demand():
    base = run_scenario(
        ScenarioRequest(demand_shock_pct=0.0, current_stock=120, model="holt_winters")
    )
    shocked = run_scenario(
        ScenarioRequest(demand_shock_pct=0.2, current_stock=120, model="holt_winters")
    )
    assert shocked.expected_demand_28d > base.expected_demand_28d


def test_short_history_raises():
    with pytest.raises(ValueError):
        _fit_predict(np.arange(5, dtype=float), "naive", 3)
