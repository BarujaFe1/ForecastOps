# ForecastOps — Methodology

## Evaluation protocol

ForecastOps uses **rolling temporal backtesting**. History is never shuffled. Each fold trains on past data and scores a future horizon.

## MVP models

| Model | Idea |
|---|---|
| Naive | Last observed value repeated |
| Seasonal naive | Same weekday from prior week |
| Moving average | Mean of last 14 days |
| Holt-Winters | Lightweight additive trend + weekly seasonality (NumPy) |

## Error metrics

- **MAE** — mean absolute error
- **MAPE** — mean absolute percentage error
- **RMSE** — root mean squared error
- **Coverage** — share of actuals inside the predicted interval

## Uncertainty

Interval fan charts widen with horizon using a **model-specific residual** normal approximation. They communicate uncertainty; they are not calibrated probabilistic forecasts for every business.

## Responsible use

ForecastOps is decision support. It must not place unattended purchase orders or staffing changes without human review of limitations and backtest quality.
