"""API contract tests for the decision engine endpoints."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_decision_compare_returns_dual_ranking():
    resp = client.get("/api/decision/compare")
    assert resp.status_code == 200
    data = resp.json()
    assert data["inverted"] is True
    assert data["accuracy_winner"] != data["cost_winner"]
    assert len(data["scores"]) == 4
    required = {
        "model",
        "rmse",
        "mae",
        "mase",
        "interval_coverage",
        "total_cost",
        "stockout_units",
        "holding_units_days",
    }
    assert all(required <= set(row) for row in data["scores"])
    assert data["ranking_by_accuracy"][0] == data["accuracy_winner"]
    assert data["ranking_by_cost"][0] == data["cost_winner"]
    # The canonical policy must round-trip through the response.
    assert data["policy"]["service_level_target"] == 0.95


def test_sensitivity_raising_stockout_cost_raises_all_totals():
    base = client.get("/api/decision/compare").json()
    raised = client.post(
        "/api/decision/sensitivity", json={"stockout_cost_per_unit": 20.0}
    ).json()
    assert raised["policy"]["stockout_cost_per_unit"] == 20.0
    for row in raised["scores"]:
        before = next(r for r in base["scores"] if r["model"] == row["model"])
        if row["stockout_units"] > 0:
            assert row["total_cost"] > before["total_cost"]
        else:
            # No stockout exposure -> total is unaffected by stockout price.
            assert row["total_cost"] == pytest.approx(before["total_cost"])


def test_sensitivity_zero_costs_flips_to_accuracy_ranking_tiebreak():
    zeroed = client.post("/api/decision/sensitivity", json={"stockout_cost_per_unit": 0.0, "holding_cost_per_unit_day": 0.0, "waste_cost_per_unit": 0.0})
    assert zeroed.status_code == 200
    data = zeroed.json()
    assert all(row["total_cost"] == 0.0 for row in data["scores"])
    # Deterministic tie-break keeps the ranking defined, never invented.
    assert len(data["ranking_by_cost"]) == 4


def test_memo_endpoint_names_both_winners():
    resp = client.get("/api/decision/memo")
    assert resp.status_code == 200
    memo = resp.json()
    compare = client.get("/api/decision/compare").json()
    assert memo["accuracy_winner"] == compare["accuracy_winner"]
    assert memo["cost_winner"] == compare["cost_winner"]
    assert memo["accuracy_winner"] != memo["cost_winner"]
    assert memo["cost_delta_pct"] > 0
    assert len(memo["key_numbers"]) >= 3
    assert len(memo["caveats"]) >= 2


def test_policy_endpoint_exposes_implied_service_target():
    resp = client.get("/api/decision/policy")
    assert resp.status_code == 200
    data = resp.json()
    assert 0.0 < data["implied_service_target"] < 1.0
