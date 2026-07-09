"""Load and summarize the synthetic daily sales demo dataset."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.models.schemas import DemoSummary

DEMO_PATH = (
    Path(__file__).resolve().parents[4] / "data" / "seed" / "daily_sales_demo.csv"
)

NOTICE = (
    "ForecastOps demo uses synthetic operational sales. It is for portfolio "
    "evaluation of forecasting, backtesting and scenario decisions — not for "
    "automated purchasing on real inventory without human review."
)


def load_demo_frame() -> pd.DataFrame:
    if not DEMO_PATH.exists():
        raise FileNotFoundError(f"Demo dataset not found at {DEMO_PATH}")
    df = pd.read_csv(DEMO_PATH, parse_dates=["date"])
    df = df.sort_values("date").reset_index(drop=True)
    return df


def load_demo_summary() -> DemoSummary:
    df = load_demo_frame()
    return DemoSummary(
        name="daily_sales_demo",
        description=(
            "365 days of synthetic daily sales for one SKU with seasonality, "
            "weekday effects and promo spikes."
        ),
        rows=int(len(df)),
        columns=list(df.columns),
        date_start=str(df["date"].min().date()),
        date_end=str(df["date"].max().date()),
        sku=str(df["sku"].iloc[0]),
        metric_focus="units_sold",
        path=str(DEMO_PATH.as_posix()),
        notice=NOTICE,
    )
