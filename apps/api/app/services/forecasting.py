"""Transparent forecasting baselines with temporal backtesting."""

from __future__ import annotations

import math
from typing import Literal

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
from app.services.demo_data import NOTICE, load_demo_frame

ModelName = Literal["naive", "seasonal_naive", "moving_average", "holt_winters"]
MODEL_NAMES: tuple[ModelName, ...] = (
    "naive",
    "seasonal_naive",
    "moving_average",
    "holt_winters",
)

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


def _fit_predict(history: np.ndarray, model: ModelName, horizon: int) -> np.ndarray:
    history = np.asarray(history, dtype=float)
    if len(history) < 14:
        raise ValueError("Need at least 14 history points")

    if model == "naive":
        return np.repeat(history[-1], horizon)

    if model == "seasonal_naive":
        season = 7
        # Same weekday from the last full season: y[-7], y[-6], ..., y[-1], then repeat.
        out = [float(history[-(season - (h % season))]) for h in range(horizon)]
        return np.asarray(out, dtype=float)

    if model == "moving_average":
        window = min(14, len(history))
        level = float(np.mean(history[-window:]))
        return np.repeat(level, horizon)

    return _holt_winters_additive(history, horizon, season=7)


def _holt_winters_additive(
    history: np.ndarray,
    horizon: int,
    season: int = 7,
    alpha: float = 0.3,
    beta: float = 0.1,
    gamma: float = 0.2,
) -> np.ndarray:
    y = np.asarray(history, dtype=float)
    n = len(y)
    if n < season * 2:
        window = min(14, n)
        return np.repeat(float(np.mean(y[-window:])), horizon)

    level = float(np.mean(y[:season]))
    trend = float((np.mean(y[season : 2 * season]) - np.mean(y[:season])) / season)
    seasonals = list(y[:season] - level)

    for t in range(n):
        value = y[t]
        seasonal = seasonals[t % season]
        last_level = level
        level = alpha * (value - seasonal) + (1 - alpha) * (level + trend)
        trend = beta * (level - last_level) + (1 - beta) * trend
        seasonals[t % season] = gamma * (value - level) + (1 - gamma) * seasonal

    out = [
        level + h * trend + seasonals[(n + h - 1) % season]
        for h in range(1, horizon + 1)
    ]
    return np.maximum(0.0, np.asarray(out, dtype=float))


def _residual_std(history: np.ndarray, model: ModelName) -> float:
    """In-sample residual scale using one-step rolling forecasts on a holdout tail."""
    y = np.asarray(history, dtype=float)
    if len(y) < 28:
        return float(np.std(y) * 0.2 + 1.0)

    holdout = min(28, len(y) // 4)
    train = y[:-holdout]
    actual = y[-holdout:]
    pred = _fit_predict(train, model, holdout)
    resid = actual - pred
    std = float(np.std(resid, ddof=1)) if len(resid) > 1 else float(np.std(resid))
    if not math.isfinite(std) or std <= 0:
        return float(np.std(y) * 0.15 + 1.0)
    return std


def _interval(
    point: np.ndarray, residual_std: float, confidence: float
) -> tuple[np.ndarray, np.ndarray]:
    z = {0.5: 0.674, 0.8: 1.282, 0.9: 1.645, 0.95: 1.96}.get(
        round(confidence, 2), 1.282
    )
    steps = np.arange(1, len(point) + 1)
    width = z * residual_std * np.sqrt(steps)
    lower = np.maximum(0.0, point - width)
    upper = point + width
    return lower, upper


def _backtest(
    y: np.ndarray, model: ModelName, horizon: int, confidence: float, folds: int = 4
) -> BacktestMetric:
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
        pred = _fit_predict(train, model, horizon)
        resid_std = _residual_std(train, model)
        lo, hi = _interval(pred, max(resid_std, 1e-6), confidence)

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


def run_forecast(payload: ForecastRequest) -> ForecastResponse:
    df = load_demo_frame()
    s = _series(df, payload.metric)
    y = s.to_numpy(dtype=float)
    pred = _fit_predict(y, payload.model, payload.horizon_days)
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
        history_points=int(len(y)),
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
    order_qty = max(0, int(math.ceil(target - payload.current_stock)))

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
