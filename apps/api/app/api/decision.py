"""Decision engine API: dual ranking, sensitivity and decision memo."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.models.decision import (
    DecisionCompareResponse,
    MemoResponse,
    PolicyView,
    ScoreRow,
    SensitivityRequest,
)
from app.services.decision_score import evaluate_all_models
from app.services.golden_fixture import build_golden_series
from app.services.inventory import implied_service_target
from app.services.policy import load_policy

router = APIRouter(tags=["decision"])

NOTICE = (
    "Scores come from rolling-origin backtests plus an inventory simulation "
    "under the current policy. Costs are scenario economics on synthetic data."
)


def _score_rows(policy) -> list[ScoreRow]:
    evals = evaluate_all_models(build_golden_series(), policy)
    rows: list[ScoreRow] = []
    for e in evals:
        s = e.score
        d = e.detail
        rows.append(
            ScoreRow(
                model=s.model,
                rmse=s.rmse,
                mae=s.mae,
                mase=s.mase,
                interval_coverage=s.interval_coverage,
                total_cost=s.total_cost,
                stockout_units=s.stockout_units,
                holding_units_days=s.holding_units_days,
                waste_units=d.waste_units,
                achieved_service_level=d.achieved_service_level,
                folds_evaluated=d.folds_evaluated,
            )
        )
    return rows


def _rankings(rows: list[ScoreRow]) -> tuple[list[str], list[str], str, str]:
    by_accuracy = sorted(rows, key=lambda r: (r.rmse, r.mae))
    by_cost = sorted(rows, key=lambda r: (r.total_cost, r.rmse))
    accuracy_names = [r.model for r in by_accuracy]
    cost_names = [r.model for r in by_cost]
    return accuracy_names, cost_names, accuracy_names[0], cost_names[0]


@router.get("/decision/compare", response_model=DecisionCompareResponse)
async def decision_compare():
    try:
        policy = load_policy()
        rows = _score_rows(policy)
        acc, cost, acc_winner, cost_winner = _rankings(rows)
        return DecisionCompareResponse(
            policy=PolicyView(**policy.model_dump()),
            scores=rows,
            ranking_by_accuracy=acc,
            ranking_by_cost=cost,
            accuracy_winner=acc_winner,
            cost_winner=cost_winner,
            inverted=acc_winner != cost_winner,
            notice=NOTICE,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/decision/sensitivity", response_model=DecisionCompareResponse)
async def decision_sensitivity(payload: SensitivityRequest):
    try:
        policy = load_policy()
        if payload.stockout_cost_per_unit is not None:
            policy.stockout_cost_per_unit = payload.stockout_cost_per_unit
        if payload.holding_cost_per_unit_day is not None:
            policy.holding_cost_per_unit_day = payload.holding_cost_per_unit_day
        if payload.waste_cost_per_unit is not None:
            policy.waste_cost_per_unit = payload.waste_cost_per_unit
        rows = _score_rows(policy)
        acc, cost, acc_winner, cost_winner = _rankings(rows)
        return DecisionCompareResponse(
            policy=PolicyView(**policy.model_dump()),
            scores=rows,
            ranking_by_accuracy=acc,
            ranking_by_cost=cost,
            accuracy_winner=acc_winner,
            cost_winner=cost_winner,
            inverted=acc_winner != cost_winner,
            notice=NOTICE,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/decision/memo", response_model=MemoResponse)
async def decision_memo():
    try:
        policy = load_policy()
        rows = _score_rows(policy)
        _, _, acc_winner, cost_winner = _rankings(rows)
        acc_row = next(r for r in rows if r.model == acc_winner)
        cost_row = next(r for r in rows if r.model == cost_winner)
        delta = (
            (acc_row.total_cost - cost_row.total_cost) / max(cost_row.total_cost, 1e-9) * 100.0
        )
        same_model = acc_winner == cost_winner
        if same_model:
            recommendation = (
                f"Under the current policy both rankings agree on {acc_winner}. "
                "Re-evaluate if stockout/holding economics change."
            )
        else:
            recommendation = (
                f"Accuracy winner {acc_winner} costs {delta:.1f}% more to operate than "
                f"{cost_winner} under the current cost policy. Use {cost_winner} unless "
                "service-level requirements override the economics; re-evaluate when "
                "stockout/holding costs change."
            )
        implied_sl = implied_service_target(
            stockout_cost_per_unit=policy.stockout_cost_per_unit,
            holding_cost_per_unit_day=policy.holding_cost_per_unit_day,
            waste_cost_per_unit=policy.waste_cost_per_unit,
            shelf_life_days=policy.shelf_life_days,
        )
        return MemoResponse(
            accuracy_winner=acc_winner,
            cost_winner=cost_winner,
            recommendation=recommendation,
            cost_delta_pct=round(delta, 1),
            key_numbers=[
                f"{acc_winner}: RMSE {acc_row.rmse} | total cost {acc_row.total_cost:.0f} | coverage {(acc_row.interval_coverage * 100):.0f}%",
                f"{cost_winner}: RMSE {cost_row.rmse} | total cost {cost_row.total_cost:.0f} | coverage {(cost_row.interval_coverage * 100):.0f}%",
                f"Implied newsvendor service target at current costs: {(implied_sl * 100):.0f}% (policy target {(policy.service_level_target * 100):.0f}%)",
            ],
            caveats=[
                NOTICE,
                "Simulation uses lost-sales semantics and expiry-based waste; no supplier MOQ or capital constraints.",
                "Ranking flips are a property of this fixture's promo structure; other demand patterns may not invert.",
            ],
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/decision/policy")
async def decision_policy():
    try:
        policy = load_policy()
        return {
            "policy": policy.model_dump(),
            "implied_service_target": round(
                implied_service_target(
                    stockout_cost_per_unit=policy.stockout_cost_per_unit,
                    holding_cost_per_unit_day=policy.holding_cost_per_unit_day,
                    waste_cost_per_unit=policy.waste_cost_per_unit,
                    shelf_life_days=policy.shelf_life_days,
                ),
                4,
            ),
        }
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
