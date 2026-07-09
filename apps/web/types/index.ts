export type PointForecast = {
  date: string;
  yhat: number;
  yhat_lower: number;
  yhat_upper: number;
};

export type BacktestMetric = {
  model: string;
  mae: number;
  mape: number;
  rmse: number;
  coverage: number;
  folds: number;
};

export type ForecastResponse = {
  model: string;
  metric: string;
  horizon_days: number;
  confidence_level: number;
  history_points: number;
  forecast: PointForecast[];
  backtest: BacktestMetric;
  action_plan: string[];
  limitations: string[];
  disclaimer: string;
};

export type ScenarioResponse = {
  scenario_label: string;
  expected_demand_28d: number;
  stockout_risk: number;
  recommended_order_qty: number;
  days_of_cover: number;
  decision_cards: string[];
  limitations: string[];
  disclaimer: string;
};

export type DemoSummary = {
  name: string;
  description: string;
  rows: number;
  columns: string[];
  date_start: string;
  date_end: string;
  sku: string;
  metric_focus: string;
  path: string;
  notice: string;
};
