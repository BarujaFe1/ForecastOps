import { assetPrefix } from "@/lib/api";
import type {
  DecisionCompare,
  DecisionCostOverrides,
  DecisionMemo,
  DecisionScoreRow,
} from "@/types/decision";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";
const FORCE_STATIC = process.env.NEXT_PUBLIC_USE_STATIC_DEMO === "1";

type FixturePayload = {
  version: number;
  scenario: string;
  policy: DecisionCompare["policy"];
  scores: DecisionScoreRow[];
  ranking_by_accuracy: string[];
  ranking_by_cost: string[];
  notice: string;
};

let fixturePromise: Promise<FixturePayload> | null = null;

async function loadFixture(): Promise<FixturePayload> {
  if (!fixturePromise) {
    fixturePromise = fetch(`${assetPrefix()}/data/decision-demo.json`, {
      cache: "force-cache",
    }).then(
      async (res) => {
        if (!res.ok)
          throw new Error(`Decision snapshot unavailable (HTTP ${res.status})`);
        return (await res.json()) as FixturePayload;
      },
    );
  }
  return fixturePromise;
}

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init);
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(detail || `Request failed (${res.status})`);
  }
  return res.json() as Promise<T>;
}

function fixtureToCompare(fixture: FixturePayload): DecisionCompare {
  return {
    policy: fixture.policy,
    scores: fixture.scores,
    ranking_by_accuracy: fixture.ranking_by_accuracy,
    ranking_by_cost: fixture.ranking_by_cost,
    accuracy_winner: fixture.ranking_by_accuracy[0],
    cost_winner: fixture.ranking_by_cost[0],
    inverted: fixture.ranking_by_accuracy[0] !== fixture.ranking_by_cost[0],
    notice: fixture.notice,
  };
}

/**
 * Total cost is linear in the unit costs given fixed simulated quantities, so
 * client-side re-scoring is exact — same math as POST /api/decision/sensitivity.
 */
export function rescoreLocally(
  payload: DecisionCompare,
  overrides: DecisionCostOverrides,
): DecisionCompare {
  const stockout = overrides.stockout_cost_per_unit ?? payload.policy.stockout_cost_per_unit;
  const holding =
    overrides.holding_cost_per_unit_day ?? payload.policy.holding_cost_per_unit_day;
  const waste = overrides.waste_cost_per_unit ?? payload.policy.waste_cost_per_unit;

  const scores = payload.scores.map((row) => ({
    ...row,
    total_cost:
      Math.round(
        (row.stockout_units * stockout +
          row.holding_units_days * holding +
          (row.waste_units ?? 0) * waste) *
          100,
      ) / 100,
  }));
  const byAccuracy = [...scores].sort((a, b) => a.rmse - b.rmse || a.mae - b.mae);
  const byCost = [...scores].sort((a, b) => a.total_cost - b.total_cost || a.rmse - b.rmse);
  return {
    ...payload,
    policy: {
      ...payload.policy,
      stockout_cost_per_unit: stockout,
      holding_cost_per_unit_day: holding,
      waste_cost_per_unit: waste,
    },
    scores,
    ranking_by_accuracy: byAccuracy.map((r) => r.model),
    ranking_by_cost: byCost.map((r) => r.model),
    accuracy_winner: byAccuracy[0].model,
    cost_winner: byCost[0].model,
    inverted: byAccuracy[0].model !== byCost[0].model,
  };
}

export async function fetchDecisionCompare(): Promise<DecisionCompare> {
  if (FORCE_STATIC) {
    return fixtureToCompare(await loadFixture());
  }
  try {
    return await requestJson<DecisionCompare>(`${API_URL}/api/decision/compare`, {
      cache: "no-store",
    });
  } catch {
    return fixtureToCompare(await loadFixture());
  }
}

export async function postSensitivity(
  overrides: DecisionCostOverrides,
): Promise<DecisionCompare | null> {
  if (FORCE_STATIC) return null; // caller falls back to rescoreLocally
  try {
    return await requestJson<DecisionCompare>(`${API_URL}/api/decision/sensitivity`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(overrides),
    });
  } catch {
    return null;
  }
}

export function buildLocalMemo(payload: DecisionCompare): DecisionMemo {
  const acc = payload.scores.find((s) => s.model === payload.accuracy_winner);
  const cost = payload.scores.find((s) => s.model === payload.cost_winner);
  if (!acc || !cost) {
    return {
      accuracy_winner: payload.accuracy_winner,
      cost_winner: payload.cost_winner,
      recommendation: "Not enough evidence to rank models.",
      cost_delta_pct: 0,
      key_numbers: [],
      caveats: [payload.notice],
    };
  }
  const delta =
    ((acc.total_cost - cost.total_cost) / Math.max(cost.total_cost, 1e-9)) * 100;
  const sameModel = payload.accuracy_winner === payload.cost_winner;
  return {
    accuracy_winner: payload.accuracy_winner,
    cost_winner: payload.cost_winner,
    recommendation: sameModel
      ? `Under the current policy both rankings agree on ${payload.accuracy_winner}. Re-evaluate if economics change.`
      : `Accuracy winner ${payload.accuracy_winner} costs ${delta.toFixed(1)}% more to operate than ${payload.cost_winner}. Use ${payload.cost_winner} unless service requirements override the economics.`,
    cost_delta_pct: Math.round(delta * 10) / 10,
    key_numbers: [
      `${acc.model}: RMSE ${acc.rmse} · cost ${acc.total_cost.toFixed(0)} · coverage ${(acc.interval_coverage * 100).toFixed(0)}%`,
      `${cost.model}: RMSE ${cost.rmse} · cost ${cost.total_cost.toFixed(0)} · coverage ${(cost.interval_coverage * 100).toFixed(0)}%`,
      `Stockout exposure: ${acc.stockout_units.toFixed(0)} units vs ${cost.stockout_units.toFixed(0)} units`,
    ],
    caveats: [
      payload.notice,
      "Ranking flips depend on this fixture's promo structure; other demand patterns may not invert.",
    ],
  };
}
