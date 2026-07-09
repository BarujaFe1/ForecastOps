from fastapi import APIRouter

router = APIRouter(tags=["methodology"])


@router.get("/methodology")
async def methodology():
    return {
        "product": "ForecastOps Simulator",
        "mvp_methods": [
            "naive",
            "seasonal_naive",
            "moving_average",
            "holt_winters_additive_lightweight",
        ],
        "scope_note": (
            "MVP lab for operational demand/inventory decision support with synthetic data. "
            "Not a production financial forecasting system."
        ),
        "evaluation": {
            "protocol": "rolling temporal backtest",
            "metrics": ["MAE", "MAPE", "RMSE", "interval_coverage"],
            "note": "No random shuffle — folds respect time order.",
        },
        "uncertainty": {
            "type": "fan chart intervals",
            "approximation": "normal residual width growing with horizon",
        },
        "out_of_scope": [
            "complex deep learning forecasters",
            "fully automated purchasing without human review",
        ],
        "responsible_use": (
            "ForecastOps is decision support for operational planning. "
            "Always read limitations and backtest metrics before acting."
        ),
    }
