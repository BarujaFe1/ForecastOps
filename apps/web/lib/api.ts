import type {
  DemoSummary,
  ForecastResponse,
  ScenarioResponse,
  BacktestMetric,
} from "@/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";
const FORCE_STATIC = process.env.NEXT_PUBLIC_USE_STATIC_DEMO === "1";

/** Base path for static assets under GitHub Pages export (inlined at build). */
export function assetPrefix(): string {
  return process.env.NEXT_PUBLIC_ASSET_PREFIX ?? "";
}

export type ModelName =
  | "naive"
  | "seasonal_naive"
  | "moving_average"
  | "holt_winters";

type Snapshot = {
  version?: string;
  demo: DemoSummary;
  forecast: ForecastResponse;
  forecasts_by_model?: Partial<Record<ModelName, ForecastResponse>>;
  models: { metric: string; models: BacktestMetric[] };
  scenario: ScenarioResponse;
  notice?: string;
};

let snapshotPromise: Promise<Snapshot> | null = null;

async function loadSnapshot(): Promise<Snapshot> {
  if (!snapshotPromise) {
    snapshotPromise = fetch(`${assetPrefix()}/demo-snapshot.json`, { cache: "force-cache" }).then(
      async (res) => {
        if (!res.ok) throw new Error(`Snapshot unavailable (HTTP ${res.status})`);
        return res.json() as Promise<Snapshot>;
      },
    );
  }
  return snapshotPromise;
}

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init);
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(detail || `Request failed (${res.status})`);
  }
  return res.json() as Promise<T>;
}

export async function fetchDemo(): Promise<DemoSummary> {
  if (FORCE_STATIC) return (await loadSnapshot()).demo;
  try {
    return await requestJson(`${API_URL}/api/demo`, { cache: "no-store" });
  } catch {
    return (await loadSnapshot()).demo;
  }
}

export async function runForecast(body: {
  model: ModelName;
  horizon_days?: number;
  metric?: "units_sold" | "revenue";
  confidence_level?: number;
}): Promise<ForecastResponse> {
  if (FORCE_STATIC) {
    const snap = await loadSnapshot();
    const byModel = snap.forecasts_by_model?.[body.model];
    if (byModel) return byModel;
    return snap.forecast;
  }
  try {
    return await requestJson(`${API_URL}/api/forecast`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  } catch {
    const snap = await loadSnapshot();
    return snap.forecasts_by_model?.[body.model] ?? snap.forecast;
  }
}

export async function runScenario(body: {
  demand_shock_pct?: number;
  lead_time_days?: number;
  service_level?: number;
  current_stock?: number;
  model?: ModelName;
}): Promise<ScenarioResponse> {
  if (FORCE_STATIC) {
    const snap = await loadSnapshot();
    const shock = body.demand_shock_pct ?? 0.1;
    const baseDemand = snap.scenario.expected_demand_28d / 1.1;
    const expected = baseDemand * (1 + shock);
    const stock = body.current_stock ?? 120;
    const daily = expected / 28;
    const days = daily > 0 ? stock / daily : 999;
    const risk = Math.max(0, Math.min(1, 1 - stock / Math.max(expected, 1)));
    const order = Math.max(
      0,
      Math.ceil(expected * (7 / 28) + risk * 25 - stock * 0.1),
    );
    return {
      ...snap.scenario,
      scenario_label: `shock=${shock >= 0 ? "+" : ""}${(shock * 100).toFixed(0)}% | static-lab`,
      expected_demand_28d: Math.round(expected * 100) / 100,
      stockout_risk: Math.round(risk * 1000) / 1000,
      recommended_order_qty: order,
      days_of_cover: Math.round(days * 100) / 100,
      decision_cards: [
        `Demanda esperada 28d (snapshot lab): ${expected.toFixed(0)} unidades.`,
        `Risco de ruptura estimado: ${(risk * 100).toFixed(0)}%.`,
        `Pedido sugerido (heurística lab): ${order} unidades.`,
        `Cobertura aproximada: ${days.toFixed(1)} dias.`,
      ],
      limitations: [
        ...(snap.scenario.limitations ?? []),
        "Static lab mode approximates scenario math client-side from the snapshot.",
      ],
    };
  }
  try {
    return await requestJson(`${API_URL}/api/scenario`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  } catch {
    return (await loadSnapshot()).scenario;
  }
}

export async function compareModels(
  metric = "units_sold",
): Promise<{ metric: string; models: BacktestMetric[] }> {
  if (FORCE_STATIC) return (await loadSnapshot()).models;
  try {
    return await requestJson(`${API_URL}/api/models/compare?metric=${metric}`, {
      cache: "no-store",
    });
  } catch {
    return (await loadSnapshot()).models;
  }
}

export function isStaticDemoMode(): boolean {
  return FORCE_STATIC;
}
