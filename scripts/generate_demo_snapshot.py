"""Regenerate the public demo snapshot used by GitHub Pages / static lab mode."""

from __future__ import annotations

import json
from pathlib import Path

from app.models.schemas import ForecastRequest, ScenarioRequest
from app.services.demo_data import load_demo_summary
from app.services.forecasting import MODEL_NAMES, compare_models, run_forecast, run_scenario


def main() -> None:
    forecasts_by_model = {
        model: run_forecast(
            ForecastRequest(model=model, horizon_days=28, metric="units_sold")
        ).model_dump()
        for model in MODEL_NAMES
    }
    out = {
        "version": "1.1.0",
        "mode": "static-lab",
        "notice": (
            "Static lab snapshot — synthetic operational forecast demo. "
            "Not production financial forecasting."
        ),
        "demo": load_demo_summary().model_dump(),
        "forecast": forecasts_by_model["holt_winters"],
        "forecasts_by_model": forecasts_by_model,
        "models": {
            "metric": "units_sold",
            "models": [m.model_dump() for m in compare_models()],
        },
        "scenario": run_scenario(
            ScenarioRequest(
                demand_shock_pct=0.1,
                current_stock=120,
                model="holt_winters",
            )
        ).model_dump(),
    }
    root = Path(__file__).resolve().parents[1]
    path = root / "apps" / "web" / "public" / "demo-snapshot.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"wrote {path} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
