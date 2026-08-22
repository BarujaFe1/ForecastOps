"""Decision scoring: accuracy + simulated operational cost per model.

Method summary (docs/DECISION_FORECASTING_METHOD.md):
- rolling-origin folds (out-of-sample only);
- per-step signed-residual quantile bands (conformal/CV+ style) from Phase 4;
- periodic-review order-up-to simulation with the policy costs;
- MASE scaled by in-sample seasonal-naive MAE of each fold's training window.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from app.models.decision import DecisionDetail, DecisionScore
from app.services.backtest import FoldResult, rolling_origin_forecasts
from app.services.inventory import simulate_policy
from app.services.models import MODEL_NAMES, ModelName
from app.services.uncertainty import conformal_band, interval_coverage


def mase_scale(train: np.ndarray, season: int = 7) -> float:
    """In-sample seasonal-naive MAE; the standard MASE denominator."""
    y = np.asarray(train, dtype=float)
    if len(y) <= season:
        return max(float(np.mean(np.abs(y - np.mean(y)))), 1e-9)
    diff = np.abs(y[season:] - y[:-season])
    scale = float(np.mean(diff))
    return scale if scale > 1e-9 else max(float(np.mean(np.abs(y))), 1e-9)


def _cumulative_forecast_fn(band_lo: np.ndarray, band_mid: np.ndarray, band_hi: np.ndarray):
    def fn(steps: int) -> tuple[float, float, float]:
        s = min(steps, len(band_mid))
        lo = float(np.sum(band_lo[:s]))
        mid = float(np.sum(band_mid[:s]))
        hi = float(np.sum(band_hi[:s]))
        return lo, mid, max(hi, mid)

    return fn


@dataclass(frozen=True)
class ModelDecisionEvaluation:
    score: DecisionScore
    detail: DecisionDetail


def evaluate_model_decision(
    y: np.ndarray,
    model: ModelName,
    policy,
    folds: int = 8,
) -> ModelDecisionEvaluation:
    horizon = int(policy.horizon_days)
    fold_results: list[FoldResult] = rolling_origin_forecasts(
        np.asarray(y, dtype=float), model, horizon, confidence=0.8, folds=folds
    )
    lowers, _mids, uppers = conformal_band(fold_results, levels=(0.1, 0.5, 0.9))

    rmse_list: list[float] = []
    mae_list: list[float] = []
    coverage_list: list[float] = []
    stockout_total = 0.0
    holding_total = 0.0
    waste_total = 0.0
    fulfilled_total = 0.0
    service_numerator = 0.0
    service_denominator = 0.0
    cost_total = 0.0

    for fold, lo_band, hi_band in zip(fold_results, lowers, uppers):
        err = fold.actual - fold.point_pred
        rmse_list.append(float(np.sqrt(np.mean(err**2))))
        mae_list.append(float(np.mean(np.abs(err))))
        coverage_list.append(interval_coverage(fold, lo_band, hi_band))

        forecast_fn = _cumulative_forecast_fn(lo_band, fold.point_pred, hi_band)
        initial_stock = float(np.sum(fold.point_pred[: int(policy.lead_time_days + policy.review_period_days)]))
        outcome = simulate_policy(
            demand_actuals=fold.actual,
            forecast_fn=forecast_fn,
            policy=policy,
            initial_stock=initial_stock,
        )
        cost_total += outcome.total_cost
        stockout_total += outcome.stockout_units
        holding_total += outcome.holding_units_days
        waste_total += outcome.waste_units
        fulfilled_total += outcome.fulfilled_units
        service_denominator += outcome.fulfilled_units + outcome.stockout_units
        service_numerator += outcome.fulfilled_units

    n_folds = max(len(rmse_list), 1)
    achieved = service_numerator / max(service_denominator, 1e-12)

    score = DecisionScore(
        model=model,
        rmse=round(float(np.mean(rmse_list)), 3),
        mae=round(float(np.mean(mae_list)), 3),
        mase=round(
            float(np.mean(mae_list)) / mase_scale(np.asarray(y)[: fold_results[0].train_end_idx]),
            3,
        )
        if fold_results
        else 0.0,
        interval_coverage=round(float(np.mean(coverage_list)), 3) if coverage_list else 0.0,
        total_cost=round(cost_total / n_folds, 2),
        stockout_units=round(stockout_total / n_folds, 2),
        holding_units_days=round(holding_total / n_folds, 2),
    )
    detail = DecisionDetail(
        waste_units=round(waste_total / n_folds, 2),
        fulfilled_units=round(fulfilled_total / n_folds, 2),
        achieved_service_level=round(achieved, 4),
        folds_evaluated=len(rmse_list),
    )
    return ModelDecisionEvaluation(score=score, detail=detail)


def evaluate_all_models(
    y: np.ndarray,
    policy,
    models: tuple[ModelName, ...] = MODEL_NAMES,
    folds: int = 8,
) -> list[ModelDecisionEvaluation]:
    return [evaluate_model_decision(y, m, policy, folds=folds) for m in models]


def rank_by_accuracy(scores: list[DecisionScore]) -> list[DecisionScore]:
    return sorted(scores, key=lambda s: (s.rmse, s.mae))


def rank_by_cost(scores: list[DecisionScore]) -> list[DecisionScore]:
    # Deterministic tie-break by RMSE so zero-cost scenarios stay stable.
    return sorted(scores, key=lambda s: (s.total_cost, s.rmse))
