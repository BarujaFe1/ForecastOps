from fastapi import APIRouter, HTTPException

from app.models.schemas import ScenarioRequest, ScenarioResponse
from app.services.forecasting import run_scenario

router = APIRouter(tags=["scenario"])


@router.post("/scenario", response_model=ScenarioResponse)
async def scenario(payload: ScenarioRequest):
    try:
        return run_scenario(payload)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=str(exc)) from exc
