import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import decision, demo, forecast, health, methodology, scenario

app = FastAPI(
    title="ForecastOps API",
    description=(
        "Operational forecasting with uncertainty: baselines, backtesting, "
        "interval forecasts and what-if scenarios for inventory decisions."
    ),
    version="0.1.0",
)

_raw = os.getenv("CORS_ORIGINS", "")
_origins = [o.strip() for o in _raw.split(",") if o.strip()] if _raw else []
_origins.extend(
    [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
)
_seen: set[str] = set()
allow_origins: list[str] = []
for o in _origins:
    if o not in _seen:
        _seen.add(o)
        allow_origins.append(o)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(demo.router, prefix="/api")
app.include_router(forecast.router, prefix="/api")
app.include_router(scenario.router, prefix="/api")
app.include_router(methodology.router, prefix="/api")
app.include_router(decision.router, prefix="/api")
