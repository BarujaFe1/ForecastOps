"""Pydantic schemas for ForecastOps API."""

from typing import Literal

from pydantic import BaseModel, Field


class ForecastRequest(BaseModel):
    model: Literal["naive", "seasonal_naive", "moving_average", "holt_winters"] = (
        "holt_winters"
    )
    horizon_days: int = Field(default=28, ge=7, le=90)
    metric: Literal["units_sold", "revenue"] = "units_sold"
    confidence_level: float = Field(default=0.8, ge=0.5, le=0.95)


class PointForecast(BaseModel):
    date: str
    yhat: float
    yhat_lower: float
    yhat_upper: float


class BacktestMetric(BaseModel):
    model: str
    mae: float
    mape: float
    rmse: float
    coverage: float
    folds: int


class ForecastResponse(BaseModel):
    model: str
    metric: str
    horizon_days: int
    confidence_level: float
    history_points: int
    forecast: list[PointForecast]
    backtest: BacktestMetric
    action_plan: list[str]
    limitations: list[str]
    disclaimer: str


class ScenarioRequest(BaseModel):
    demand_shock_pct: float = Field(
        default=0.0,
        ge=-0.5,
        le=0.8,
        description="Relative demand change, e.g. 0.15 = +15%",
    )
    lead_time_days: int = Field(default=7, ge=1, le=30)
    service_level: float = Field(default=0.95, ge=0.8, le=0.99)
    current_stock: int = Field(default=120, ge=0)
    model: Literal["naive", "seasonal_naive", "moving_average", "holt_winters"] = (
        "holt_winters"
    )


class ScenarioResponse(BaseModel):
    scenario_label: str
    expected_demand_28d: float
    stockout_risk: float
    recommended_order_qty: int
    days_of_cover: float
    decision_cards: list[str]
    limitations: list[str]
    disclaimer: str


class DemoSummary(BaseModel):
    name: str
    description: str
    rows: int
    columns: list[str]
    date_start: str
    date_end: str
    sku: str
    metric_focus: str
    path: str
    notice: str
