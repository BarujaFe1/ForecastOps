"""Golden counterexample fixture: deterministic synthetic demand where the
RMSE winner is the most expensive model operationally.

Story: weekly promo Fridays with variable magnitude. ``seasonal_naive`` tracks
the calendar precisely (best RMSE/MAE/MASE) but plans lean buffers sized to
last week's promo — when magnitudes jump it stocks out at $8/unit. Flat
baselines keep fat constant buffers that look dumb on squared error yet ride
out promos at $0.35/unit-day holding.

Frozen parameters (chosen once during calibration, then locked):
    n_days=363, base=15, noise sigma=1.5, promo every t%7==4 (t>=28),
    magnitude N(55, 25^2) clipped at >=10, seed=11.
"""

from __future__ import annotations

import numpy as np

from app.models.decision import DecisionScore
from app.services.decision_score import (
    ModelDecisionEvaluation,
    evaluate_all_models,
)

GOLDEN_SEED = 11
GOLDEN_N_DAYS = 363
GOLDEN_BASE = 15.0
GOLDEN_NOISE_STD = 1.5
GOLDEN_PROMO_MEAN = 55.0
GOLDEN_PROMO_STD = 25.0
GOLDEN_PROMO_MIN = 10.0


def build_golden_series(
    n_days: int = GOLDEN_N_DAYS,
    seed: int = GOLDEN_SEED,
    promo_mean: float = GOLDEN_PROMO_MEAN,
    promo_std: float = GOLDEN_PROMO_STD,
) -> np.ndarray:
    rng = np.random.default_rng(seed)
    y = np.full(n_days, GOLDEN_BASE) + rng.normal(0, GOLDEN_NOISE_STD, n_days)
    for t in range(n_days):
        if t % 7 == 4 and t >= 28:  # promo Fridays after warmup
            y[t] += max(GOLDEN_PROMO_MIN, rng.normal(promo_mean, promo_std))
    return np.maximum(y, 0.0)


def golden_evaluations(policy) -> list[ModelDecisionEvaluation]:
    y = build_golden_series()
    return evaluate_all_models(y, policy)


def accuracy_winner(scores: list[DecisionScore]) -> DecisionScore:
    return min(scores, key=lambda s: (s.rmse, s.mae))


def cost_loser(scores: list[DecisionScore]) -> DecisionScore:
    return max(scores, key=lambda s: s.total_cost)
