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
