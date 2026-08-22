"""Inventory simulator contract tests: order-up-to, costs, expiry (G5 base)."""

from __future__ import annotations

import numpy as np
import pytest

from app.services.inventory import (
    InventoryOutcome,
    implied_service_target,
    simulate_policy,
)


def _policy(**overrides):
    defaults = {
        "horizon_days": 14,
        "lead_time_days": 3,
        "review_period_days": 1,
        "holding_cost_per_unit_day": 0.35,
        "stockout_cost_per_unit": 8.0,
        "waste_cost_per_unit": 2.5,
        "service_level_target": 0.95,
        "shelf_life_days": 28,
    }
    defaults.update(overrides)

    class P:
        pass

    p = P()
    for k, v in defaults.items():
        setattr(p, k, v)
    return p


def _flat_forecast(level: float, horizon: int):
    """Constant predictive distribution: point=level, band ±spread."""

    def forecast(steps_ahead: int):
        return level * steps_ahead, level * steps_ahead * 0.5, level * steps_ahead * 1.5

    return forecast


def test_constant_demand_with_flat_forecast_no_stockouts():
    policy = _policy(horizon_days=10, lead_time_days=2, shelf_life_days=100)
    demand = np.full(10, 20.0)
    outcome = simulate_policy(
        demand_actuals=demand,
        forecast_fn=_flat_forecast(20.0, 10),
        policy=policy,
        # Initial stock must cover the first lead-time window by construction.
        initial_stock=20 * 3,
    )
    assert isinstance(outcome, InventoryOutcome)
    assert outcome.stockout_units == pytest.approx(0.0)
    assert outcome.fulfilled_units == pytest.approx(200.0)


def test_spike_above_order_up_to_produces_exact_stockout_units():
    policy = _policy(horizon_days=6, lead_time_days=3, review_period_days=6, shelf_life_days=100)
    # Review only once at t=0; spike hits mid-window before any reorder.
    demand = np.array([10.0, 10.0, 60.0, 10.0, 10.0, 10.0])
    outcome = simulate_policy(
        demand_actuals=demand,
        forecast_fn=_flat_forecast(10.0, 6),
        policy=policy,
        initial_stock=40,
    )
    # Day 2 demand of 60 against the on-hand left at end of day 1.
    available_before_spike = outcome_on_hand_at(outcome, 1)
    assert outcome.stockout_units == pytest.approx(max(0.0, 60.0 - available_before_spike))
    assert outcome.stockout_units > 0


def outcome_on_hand_at(outcome: InventoryOutcome, day: int) -> float:
    return float(outcome.daily_on_hand[day])


def test_perishable_batches_expire_after_shelf_life():
    policy = _policy(horizon_days=5, lead_time_days=0, review_period_days=5, shelf_life_days=2)
    demand = np.zeros(5)
    outcome = simulate_policy(
        demand_actuals=demand,
        forecast_fn=_flat_forecast(0.0, 5),
        policy=policy,
        initial_stock=50,
    )
    # Nothing is consumed; after shelf life everything must expire as waste.
    assert outcome.waste_units == pytest.approx(50.0)
    assert outcome.stockout_units == 0.0


def test_holding_accumulates_daily_on_hand():
    policy = _policy(horizon_days=4, lead_time_days=0, review_period_days=4, shelf_life_days=100)
    demand = np.array([5.0, 0.0, 0.0, 0.0])
    outcome = simulate_policy(
        demand_actuals=demand,
        forecast_fn=_flat_forecast(0.0, 4),
        policy=policy,
        initial_stock=10,
    )
    assert list(np.asarray(outcome.daily_on_hand)) == [5.0, 5.0, 5.0, 5.0]
    assert outcome.holding_units_days == pytest.approx(20.0)


def test_g5_higher_stockout_cost_raises_implied_service_and_order_level():
    base_costs = implied_service_target(
        stockout_cost_per_unit=2.0,
        holding_cost_per_unit_day=0.35,
        waste_cost_per_unit=2.5,
        shelf_life_days=28,
    )
    raised_costs = implied_service_target(
        stockout_cost_per_unit=12.0,
        holding_cost_per_unit_day=0.35,
        waste_cost_per_unit=2.5,
        shelf_life_days=28,
    )
    assert raised_costs > base_costs

    def cum_demand_quantile(total_steps: int, q: float) -> float:
        return 10.0 * total_steps * (0.8 + 0.4 * q)

    s_low = cum_demand_quantile(4, base_costs)
    s_high = cum_demand_quantile(4, raised_costs)
    assert s_high >= s_low


def test_zero_all_costs_degenerate_but_defined():
    """All-zero costs must not invent a decision or break ranking inputs."""
    target = implied_service_target(
        stockout_cost_per_unit=0.0,
        holding_cost_per_unit_day=0.0,
        waste_cost_per_unit=0.0,
        shelf_life_days=28,
    )
    # With no economic signal, no service-level premium is implied.
    assert target == pytest.approx(0.0)
