"""Forecast orchestration: baselines, backtesting, scenarios and comparison.

Domain logic lives in dedicated services:
- ``app.services.models`` — model registry (fit/predict);
- ``app.services.uncertainty`` — residual scale + intervals;
- ``app.services.backtest`` — temporal walk-forward evaluation.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

from app.models.schemas import (
    BacktestMetric,
    ForecastRequest,
    ForecastResponse,
    PointForecast,
    ScenarioRequest,
    ScenarioResponse,
)
from app.services import backtest as backtest_service
from app.services import uncertainty as uncertainty_service
from app.services.demo_data import NOTICE, load_demo_frame
from app.services.models import MODEL_NAMES, ModelName, fit_predict

DISCLAIMER = (
    "ForecastOps communicates uncertainty and evaluation, not certainty. "
    "Use forecasts as decision support with explicit limitations — never as "
    "unguarded automated purchase or staffing orders."
)


def _series(df: pd.DataFrame, metric: str) -> pd.Series:
    if metric not in df.columns:
        raise ValueError(f"Metric '{metric}' not found")
    s = df.set_index("date")[metric].astype(float)
    s = s.asfreq("D")
    if s.isna().any():
        s = s.interpolate(limit_direction="both")
    return s


def _residual_std(history: np.ndarray, model: ModelName) -> float:
    return uncertainty_service.residual_std(
        history, fit_predict=fit_predict, model=model
    )


def _interval(
    point: np.ndarray, residual_std: float, confidence: float
) -> tuple[np.ndarray, np.ndarray]:
    return uncertainty_service.normal_interval(point, residual_std, confidence)


def _backtest(
    y: np.ndarray, model: ModelName, horizon: int, confidence: float, folds: int = 4
) -> BacktestMetric:
    return backtest_service.backtest_metric(
        y,
        model,
        horizon,
        confidence,
        fit_predict=fit_predict,
        interval_fn=_interval,
        residual_scale_fn=_residual_std,
        folds=folds,
    )


def run_forecast(payload: ForecastRequest) -> ForecastResponse:
    df = load_demo_frame()
    s = _series(df, payload.metric)
    y = s.to_numpy(dtype=float)
    pred = fit_predict(y, payload.model, payload.horizon_days)
    resid_std = _residual_std(y, payload.model)
    lo, hi = _interval(pred, resid_std, payload.confidence_level)
    last_date = s.index.max()
    points: list[PointForecast] = [
        PointForecast(
            date=(last_date + pd.Timedelta(days=i + 1)).date().isoformat(),
            yhat=round(float(pred[i]), 2),
            yhat_lower=round(float(lo[i]), 2),
            yhat_upper=round(float(hi[i]), 2),
        )
        for i in range(payload.horizon_days)
    ]

    bt = _backtest(
        y, payload.model, min(14, payload.horizon_days), payload.confidence_level
    )
    mean_yhat = float(np.mean(pred))
    action_plan = [
        f"Planejar cobertura para ~{mean_yhat:.0f} unidades/dia no horizonte de {payload.horizon_days} dias.",
        "Comparar MAE/MAPE do backtest antes de trocar o modelo em produção.",
        "Usar o intervalo superior como buffer de serviço em picos promocionais.",
        "Revisar cenários 'e se' antes de emitir pedido de compra.",
    ]
    limitations = [
        "Baseline transparente: não é deep learning nem modelo causal.",
        "Intervalos usam aproximação normal e ampliam com o horizonte.",
        "Dataset demo sintético — métricas não generalizam para outro negócio sem retreinamento.",
        "Eventos externos não modelados (feriados avançados, rupturas de fornecedor).",
    ]

    return ForecastResponse(
        model=payload.model,
        metric=payload.metric,
        horizon_days=payload.horizon_days,
        confidence_level=payload.confidence_level,
        history_points=len(y),
        forecast=points,
        backtest=bt,
        action_plan=action_plan,
        limitations=limitations,
        disclaimer=DISCLAIMER,
    )


def run_scenario(payload: ScenarioRequest) -> ScenarioResponse:
    forecast = run_forecast(
        ForecastRequest(model=payload.model, horizon_days=28, metric="units_sold")
    )
    base = np.array([p.yhat for p in forecast.forecast], dtype=float)
    shocked = base * (1.0 + payload.demand_shock_pct)
    expected = float(shocked.sum())
    daily = float(shocked.mean()) if len(shocked) else 0.0
    days_cover = float(payload.current_stock / daily) if daily > 0 else float("inf")

    z = {0.8: 0.84, 0.9: 1.28, 0.95: 1.65, 0.99: 2.33}.get(
        round(payload.service_level, 2), 1.65
    )
    demand_std = float(np.std(shocked)) if len(shocked) > 1 else daily * 0.2
    safety = z * demand_std * math.sqrt(payload.lead_time_days)
    target = expected * (payload.lead_time_days / 28.0) + safety
    order_qty = max(0, math.ceil(target - payload.current_stock))

    cover_ratio = payload.current_stock / max(expected, 1.0)
    stockout_risk = float(max(0.0, min(1.0, 1.0 - cover_ratio)))
    if payload.demand_shock_pct > 0:
        stockout_risk = min(1.0, stockout_risk + payload.demand_shock_pct * 0.5)

    label = (
        f"shock={payload.demand_shock_pct:+.0%} | lead={payload.lead_time_days}d | "
        f"SL={payload.service_level:.0%}"
    )
    cards = [
        f"Demanda esperada 28d sob cenário: {expected:.0f} unidades.",
        f"Risco de ruptura estimado: {stockout_risk:.0%}.",
        f"Pedido sugerido: {order_qty} unidades (estoque atual {payload.current_stock}).",
        f"Cobertura aproximada: {days_cover:.1f} dias ao ritmo projetado.",
    ]
    limitations = [
        "Simulação determinística sobre forecast baseline — não é otimização estocástica completa.",
        "Service level usa buffer gaussiano simplificado.",
        "Não modela restrições de fornecedor, MOQ ou custo de capital.",
    ]
    return ScenarioResponse(
        scenario_label=label,
        expected_demand_28d=round(expected, 2),
        stockout_risk=round(stockout_risk, 3),
        recommended_order_qty=order_qty,
        days_of_cover=round(days_cover if math.isfinite(days_cover) else 999.0, 2),
        decision_cards=cards,
        limitations=limitations,
        disclaimer=NOTICE,
    )


def compare_models(metric: str = "units_sold") -> list[BacktestMetric]:
    df = load_demo_frame()
    y = _series(df, metric).to_numpy(dtype=float)
    return [_backtest(y, m, 14, 0.8) for m in MODEL_NAMES]
