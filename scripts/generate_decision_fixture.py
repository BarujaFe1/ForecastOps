"""Generate the deterministic decision-engine fixture consumed by the static demo.

Writes ``data/fixtures/golden_counterexample.json`` containing the synthetic
series, the canonical policy, per-model DecisionScore rows and both rankings.
Every number in docs/UI comes from this file — nothing is hand-typed.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "apps" / "api"))

from app.models.decision import DecisionScore
from app.services.decision_score import rank_by_accuracy, rank_by_cost
from app.services.golden_fixture import (
    GOLDEN_SEED,
    build_golden_series,
    golden_evaluations,
)
from app.services.policy import load_policy

REPO_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = REPO_ROOT / "data" / "fixtures" / "golden_counterexample.json"


def build_fixture() -> dict:
    policy = load_policy()
    y = build_golden_series()
    evals = golden_evaluations(policy)
    scores = [e.score for e in evals]

    def row(s: DecisionScore) -> dict:
        return {
            "model": s.model,
            "rmse": s.rmse,
            "mae": s.mae,
            "mase": s.mase,
            "interval_coverage": s.interval_coverage,
            "total_cost": s.total_cost,
            "stockout_units": s.stockout_units,
            "holding_units_days": s.holding_units_days,
            "waste_units": detail_by_model[s.model].waste_units,
            "achieved_service_level": detail_by_model[s.model].achieved_service_level,
            "folds_evaluated": detail_by_model[s.model].folds_evaluated,
        }

    detail_by_model = {e.score.model: e.detail for e in evals}
    return {
        "version": 1,
        "scenario": "golden_counterexample",
        "provenance": {
            "generator": "scripts/generate_decision_fixture.py",
            "seed": GOLDEN_SEED,
            "data": "synthetic weekly-promo demand fixture",
        },
        "policy": policy.model_dump(),
        "series": {
            "n_days": int(len(y)),
            "dates_start_offset_days": 0,
            "values": [round(float(v), 3) for v in y],
        },
        "scores": [row(s) for s in scores],
        "ranking_by_accuracy": [s.model for s in rank_by_accuracy(scores)],
        "ranking_by_cost": [s.model for s in rank_by_cost(scores)],
        "details": {
            model: {
                "waste_units": d.waste_units,
                "fulfilled_units": d.fulfilled_units,
                "achieved_service_level": d.achieved_service_level,
                "folds_evaluated": d.folds_evaluated,
            }
            for model, d in detail_by_model.items()
        },
        "notice": (
            "Deterministic synthetic fixture. Costs are scenario economics, "
            "not a claim about any real business."
        ),
    }


def main() -> None:
    fixture = build_fixture()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(fixture, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {OUTPUT_PATH} ({OUTPUT_PATH.stat().st_size} bytes)")
    print("accuracy ranking:", " > ".join(fixture["ranking_by_accuracy"]))
    print("cost ranking:    ", " > ".join(reversed(fixture["ranking_by_cost"])))


if __name__ == "__main__":
    main()
