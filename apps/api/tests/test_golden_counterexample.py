"""GOLDEN SCENARIO G4: the RMSE winner must be the most expensive model.

Also covers G6 (all-zero costs keep ranking defined, no invented decisions)
and determinism of the full decision pipeline.
"""

from __future__ import annotations

import copy

import numpy as np
import pytest

from app.services.decision_score import rank_by_accuracy, rank_by_cost
from app.services.golden_fixture import (
    accuracy_winner,
    build_golden_series,
    cost_loser,
    golden_evaluations,
)


@pytest.fixture(scope="module")
def evaluations(load_default_policy):
    return golden_evaluations(load_default_policy)


def test_g4_accuracy_winner_is_cost_loser(evaluations):
    scores = [e.score for e in evaluations]
    acc = accuracy_winner(scores)
    loser = cost_loser(scores)
    assert acc.model == loser.model
    # The memorably wrong outcome: best RMSE, worst operational cost.
    assert acc.total_cost == max(s.total_cost for s in scores)
    assert acc.rmse == min(s.rmse for s in scores)


def test_g4_seasonal_naive_beats_every_model_on_rmse(evaluations):
    scores = [e.score for e in evaluations]
    snaive = next(s for s in scores if s.model == "seasonal_naive")
    for other in scores:
        if other.model != "seasonal_naive":
            assert snaive.rmse < other.rmse


def test_g4_flat_baseline_undersells_seasonal_naive_on_cost(evaluations):
    scores = [e.score for e in evaluations]
    snaive = next(s for s in scores if s.model == "seasonal_naive")
    flat = next(s for s in scores if s.model == "moving_average")
    assert flat.total_cost < snaive.total_cost
    # Mechanism check: the flat model avoids stockouts by holding buffer stock.
    assert flat.stockout_units < snaive.stockout_units


def test_pipeline_is_deterministic(load_default_policy):
    first = [e.score for e in golden_evaluations(load_default_policy)]
    second = [e.score for e in golden_evaluations(load_default_policy)]
    assert first == second


def test_series_fixture_is_deterministic():
    a = build_golden_series()
    b = build_golden_series()
    assert np.array_equal(a, b)
    assert len(a) == 363
    assert float(a.mean()) > 15.0  # promos lift the mean above baseline


def test_g6_all_zero_costs_keep_ranking_defined(load_default_policy):
    policy = copy.deepcopy(load_default_policy)
    policy.holding_cost_per_unit_day = 0.0
    policy.stockout_cost_per_unit = 0.0
    policy.waste_cost_per_unit = 0.0

    evals = golden_evaluations(policy)
    scores = [e.score for e in evals]
    assert all(s.total_cost == 0.0 for s in scores)

    # Ranking must remain deterministic (tie-break by RMSE), never invented.
    ranked = rank_by_cost(scores)
    assert len(ranked) == len(scores)
    assert ranked[0].model == rank_by_accuracy(scores)[0].model


def test_g6_zero_costs_do_not_imply_service_premium(load_default_policy):
    from app.services.inventory import implied_service_target

    policy = load_default_policy
    assert (
        implied_service_target(
            stockout_cost_per_unit=0.0,
            holding_cost_per_unit_day=0.0,
            waste_cost_per_unit=0.0,
            shelf_life_days=policy.shelf_life_days,
        )
        == 0.0
    )
