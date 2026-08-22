"""Characterization tests locking current public behavior before service extraction.

These values were generated from the pre-refactor implementation on the synthetic
demo dataset. They must stay identical across the backtest/uncertainty extraction
so the refactor is provably behavior-preserving.
"""

from __future__ import annotations

from app.models.schemas import ForecastRequest
from app.services.forecasting import compare_models, run_forecast

GOLDEN_COMPARE = {
    "naive": {"mae": 5.232, "mape": 31.211, "rmse": 6.361, "coverage": 0.946, "folds": 4},
    "seasonal_naive": {
        "mae": 4.839,
        "mape": 30.55,
        "rmse": 5.867,
        "coverage": 0.982,
        "folds": 4,
    },
    "moving_average": {
        "mae": 4.454,
        "mape": 29.707,
        "rmse": 5.445,
        "coverage": 0.964,
        "folds": 4,
    },
    "holt_winters": {
        "mae": 4.795,
        "mape": 30.531,
        "rmse": 5.803,
        "coverage": 0.946,
        "folds": 4,
    },
}


def test_compare_models_metrics_unchanged_by_extraction():
    rows = compare_models("units_sold")
    assert len(rows) == 4
    for row in rows:
        expected = GOLDEN_COMPARE[row.model]
        assert row.mae == expected["mae"], row.model
        assert row.mape == expected["mape"], row.model
        assert row.rmse == expected["rmse"], row.model
        assert row.coverage == expected["coverage"], row.model
        assert row.folds == expected["folds"], row.model


def test_run_forecast_points_unchanged_by_extraction():
    result = run_forecast(ForecastRequest(model="holt_winters", horizon_days=14))
    first_five = [p.yhat for p in result.forecast][:5]
    assert first_five == [14.79, 16.86, 16.36, 20.03, 24.14]
    assert result.backtest.rmse == GOLDEN_COMPARE["holt_winters"]["rmse"]
