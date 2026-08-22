"""Decision policy contract tests (G-contract for Phase 2)."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.services.policy import (
    DEFAULT_POLICY_PATH,
    PolicyConfig,
    load_policy,
)

CANONICAL_DEFAULTS = {
    "horizon_days": 14,
    "lead_time_days": 3,
    "review_period_days": 1,
    "holding_cost_per_unit_day": 0.35,
    "stockout_cost_per_unit": 8.0,
    "waste_cost_per_unit": 2.5,
    "service_level_target": 0.95,
    "shelf_life_days": 28,
}


def test_default_policy_file_exists():
    assert Path(DEFAULT_POLICY_PATH).exists()


def test_load_policy_canonical_defaults():
    policy = load_policy()
    assert isinstance(policy, PolicyConfig)
    for field, expected in CANONICAL_DEFAULTS.items():
        assert getattr(policy, field) == expected, field


def test_load_policy_from_custom_path(tmp_path):
    file = tmp_path / "custom.yml"
    file.write_text(
        "version: 1\n"
        "policy:\n"
        "  horizon_days: 21\n"
        "  lead_time_days: 5\n"
        "  review_period_days: 2\n"
        "  holding_cost_per_unit_day: 0.10\n"
        "  stockout_cost_per_unit: 12.0\n"
        "  waste_cost_per_unit: 4.0\n"
        "  service_level_target: 0.90\n"
        "  shelf_life_days: 14\n",
        encoding="utf-8",
    )
    policy = load_policy(file)
    assert policy.horizon_days == 21
    assert policy.stockout_cost_per_unit == 12.0


def test_policy_rejects_service_level_out_of_range(tmp_path):
    file = tmp_path / "bad.yml"
    file.write_text(
        "version: 1\npolicy:\n  service_level_target: 1.5\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError):
        load_policy(file)


def test_policy_rejects_negative_costs(tmp_path):
    file = tmp_path / "bad.yml"
    file.write_text(
        "version: 1\npolicy:\n  stockout_cost_per_unit: -1\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError):
        load_policy(file)


def test_policy_rejects_unknown_version(tmp_path):
    file = tmp_path / "bad.yml"
    file.write_text("version: 99\npolicy: {}\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_policy(file)
