import type {
  DemoSummary,
  ForecastResponse,
  ScenarioResponse,
  BacktestMetric,
} from "@/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

export async function fetchDemo(): Promise<DemoSummary> {
  const res = await fetch(`${API_URL}/api/demo`, { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to load demo dataset summary");
  return res.json();
}

export async function runForecast(body: {
  model: "naive" | "seasonal_naive" | "moving_average" | "holt_winters";
  horizon_days?: number;
  metric?: "units_sold" | "revenue";
  confidence_level?: number;
}): Promise<ForecastResponse> {
  const res = await fetch(`${API_URL}/api/forecast`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(detail || "Forecast request failed");
  }
  return res.json();
}

export async function runScenario(body: {
  demand_shock_pct?: number;
  lead_time_days?: number;
  service_level?: number;
  current_stock?: number;
  model?: "naive" | "seasonal_naive" | "moving_average" | "holt_winters";
}): Promise<ScenarioResponse> {
  const res = await fetch(`${API_URL}/api/scenario`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(detail || "Scenario request failed");
  }
  return res.json();
}

export async function compareModels(
  metric = "units_sold",
): Promise<{ metric: string; models: BacktestMetric[] }> {
  const res = await fetch(`${API_URL}/api/models/compare?metric=${metric}`, {
    cache: "no-store",
  });
  if (!res.ok) throw new Error("Failed to compare models");
  return res.json();
}
