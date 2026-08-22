"""Decision-layer schemas: canonical DecisionScore contract."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DecisionScore:
    """Canonical contract (PROJECT_CONTEXT_PACK 01_DESIGN_SPEC §6).

    Accuracy metrics and operational-decision metrics side by side, so ranking
    by RMSE and ranking by business cost can visibly disagree."""

    model: str
    rmse: float
    mae: float
    mase: float
    interval_coverage: float
    total_cost: float
    stockout_units: float
    holding_units_days: float


@dataclass(frozen=True)
class DecisionDetail:
    """Extended diagnostics beyond the canonical contract fields."""

    waste_units: float
    fulfilled_units: float
    achieved_service_level: float
    folds_evaluated: int


@dataclass(frozen=True)
class PolicySensitivityPoint:
    """One point of the cost-sensitivity curve for a single model."""

    stockout_cost_per_unit: float
    total_cost: float

from pydantic import BaseModel, Field


class PolicyView(BaseModel):
    horizon_days: int
    lead_time_days: int
    review_period_days: int
    holding_cost_per_unit_day: float
    stockout_cost_per_unit: float
    waste_cost_per_unit: float
    service_level_target: float
    shelf_life_days: int


class ScoreRow(BaseModel):
    model: str
    rmse: float
    mae: float
    mase: float
    interval_coverage: float
    total_cost: float
    stockout_units: float
    holding_units_days: float
    waste_units: float = 0.0
    achieved_service_level: float | None = None
    folds_evaluated: int | None = None


class DecisionCompareResponse(BaseModel):
    policy: PolicyView
    scores: list[ScoreRow]
    ranking_by_accuracy: list[str]
    ranking_by_cost: list[str]
    accuracy_winner: str
    cost_winner: str
    inverted: bool
    notice: str


class SensitivityRequest(BaseModel):
    stockout_cost_per_unit: float | None = Field(default=None, ge=0.0)
    holding_cost_per_unit_day: float | None = Field(default=None, ge=0.0)
    waste_cost_per_unit: float | None = Field(default=None, ge=0.0)


class MemoResponse(BaseModel):
    accuracy_winner: str
    cost_winner: str
    recommendation: str
    cost_delta_pct: float
    key_numbers: list[str]
    caveats: list[str]
