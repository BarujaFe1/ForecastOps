from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "forecastops-api",
        "version": "0.1.0",
        "notice": "Forecasts include uncertainty intervals and temporal backtesting.",
    }
