export type DecisionPolicy = {
  horizon_days: number;
  lead_time_days: number;
  review_period_days: number;
  holding_cost_per_unit_day: number;
  stockout_cost_per_unit: number;
  waste_cost_per_unit: number;
  service_level_target: number;
  shelf_life_days: number;
};

export type DecisionScoreRow = {
  model: string;
  rmse: number;
  mae: number;
  mase: number;
  interval_coverage: number;
  total_cost: number;
  stockout_units: number;
  holding_units_days: number;
  waste_units?: number;
  achieved_service_level?: number | null;
  folds_evaluated?: number | null;
};

export type DecisionCompare = {
  policy: DecisionPolicy;
  scores: DecisionScoreRow[];
  ranking_by_accuracy: string[];
  ranking_by_cost: string[];
  accuracy_winner: string;
  cost_winner: string;
  inverted: boolean;
  notice: string;
};

export type DecisionCostOverrides = {
  stockout_cost_per_unit?: number;
  holding_cost_per_unit_day?: number;
  waste_cost_per_unit?: number;
};

export type DecisionMemo = {
  accuracy_winner: string;
  cost_winner: string;
  recommendation: string;
  cost_delta_pct: number;
  key_numbers: string[];
  caveats: string[];
};
