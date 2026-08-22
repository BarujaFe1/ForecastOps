"""Inventory simulator: periodic-review order-up-to policy with cost accounting.

Semantics (documented in docs/DECISION_FORECASTING_METHOD.md):
- lost sales (unmet demand is a stockout, not a backorder);
- FIFO consumption; batches expire after ``shelf_life_days`` (waste);
- review every ``review_period_days``; orders arrive ``lead_time_days`` later;
- order-up-to target uses the predictive cumulative-demand distribution at the
  policy's service level target.
"""

from __future__ import annotations

from collections import deque
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class InventoryOutcome:
    stockout_units: float
    holding_units_days: float
    waste_units: float
    fulfilled_units: float
    total_cost: float
    daily_on_hand: tuple[float, ...]
    orders_placed: tuple[float, ...]
    achieved_service_level: float


@dataclass
class _Batch:
    units: float
    age_days: int = 0


def implied_service_target(
    stockout_cost_per_unit: float,
    holding_cost_per_unit_day: float,
    waste_cost_per_unit: float,
    shelf_life_days: int,
) -> float:
    """Newsvendor critical ratio under this policy's economics.

    Underage cost = stockout penalty. Overage cost = waste + holding across a
    shelf life. All-zero costs imply zero economic signal (never fabricate a
    premium decision).
    """
    underage = float(stockout_cost_per_unit)
    overage = float(waste_cost_per_unit) + float(holding_cost_per_unit_day) * int(
        shelf_life_days
    )
    if underage + overage <= 0:
        return 0.0
    return underage / (underage + overage)


def _cumulative_quantile(forecast_fn: Callable[[int], tuple[float, float, float]], steps: int, q: float) -> float:
    lo, _mid, hi = forecast_fn(steps)
    return float(lo + (hi - lo) * q)


def simulate_policy(
    demand_actuals: np.ndarray,
    forecast_fn: Callable[[int], tuple[float, float, float]],
    policy,
    initial_stock: float = 0.0,
    service_target: float | None = None,
) -> InventoryOutcome:
    """Simulate a periodic-review order-up-to policy over realized demand."""
    horizon = len(demand_actuals)
    if horizon == 0:
        raise ValueError("demand_actuals must not be empty")
    target_q = (
        float(policy.service_level_target) if service_target is None else service_target
    )
    lead = int(policy.lead_time_days)
    review = int(policy.review_period_days)
    shelf_life = int(policy.shelf_life_days)

    batches: deque[_Batch] = deque([_Batch(units=float(initial_stock))]) if initial_stock > 0 else deque()
    pipeline: dict[int, float] = {}
    daily_on_hand: list[float] = []
    orders_placed: list[float] = []
    stockout_total = 0.0
    fulfilled_total = 0.0
    holding_total = 0.0
    wasted_total = 0.0

    for day in range(horizon):
        # 1. inbound arrivals land at start of day
        arriving = pipeline.pop(day, 0.0)
        if arriving > 0:
            batches.append(_Batch(units=arriving))

        # 2. periodic review: place order to reach order-up-to level
        if day % review == 0:
            on_hand = sum(b.units for b in batches)
            in_transit = sum(pipeline.values())
            position = on_hand + in_transit
            steps = min(lead + review, max(horizon - day, 1))
            level_s = _cumulative_quantile(forecast_fn, steps, target_q)
            order_qty = max(0.0, level_s - position)
            if order_qty > 0:
                pipeline[day + lead] = pipeline.get(day + lead, 0.0) + order_qty
            orders_placed.append(order_qty)

        # 3. demand consumes FIFO
        need = float(demand_actuals[day])
        while need > 0 and batches:
            front = batches[0]
            take = min(front.units, need)
            front.units -= take
            need -= take
            fulfilled_total += take
            if front.units <= 1e-12:
                batches.popleft()
        if need > 0:
            stockout_total += need

        # 4. end of day: holding accrues on remaining stock; batches age & expire
        remaining = sum(b.units for b in batches)
        holding_total += remaining
        daily_on_hand.append(remaining)
        survivors: deque[_Batch] = deque()
        for batch in batches:
            batch.age_days += 1
            if batch.age_days >= shelf_life:
                wasted_total += batch.units
            else:
                survivors.append(batch)
        batches = survivors

    achieved = fulfilled_total / max(fulfilled_total + stockout_total, 1e-12)
    total_cost = (
        stockout_total * float(policy.stockout_cost_per_unit)
        + holding_total * float(policy.holding_cost_per_unit_day)
        + wasted_total * float(policy.waste_cost_per_unit)
    )
    return InventoryOutcome(
        stockout_units=round(stockout_total, 6),
        holding_units_days=round(holding_total, 6),
        waste_units=round(wasted_total, 6),
        fulfilled_units=round(fulfilled_total, 6),
        total_cost=round(total_cost, 6),
        daily_on_hand=tuple(round(v, 6) for v in daily_on_hand),
        orders_placed=tuple(round(v, 6) for v in orders_placed),
        achieved_service_level=round(achieved, 6),
    )
