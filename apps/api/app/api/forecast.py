from fastapi import APIRouter, HTTPException

from app.models.schemas import ForecastRequest, ForecastResponse
from app.services.forecasting import compare_models, run_forecast

router = APIRouter(tags=["forecast"])


@router.post("/forecast", response_model=ForecastResponse)
async def forecast(payload: ForecastRequest):
    try:
        return run_forecast(payload)
    except Exception as exc:  # noqa: BLE001 — surface clean API errors
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/models/compare")
async def models_compare(metric: str = "units_sold"):
    try:
        return {"metric": metric, "models": compare_models(metric)}
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=str(exc)) from exc
