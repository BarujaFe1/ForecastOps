"use client";

import { useEffect, useState, useTransition } from "react";
import { ForecastChart } from "@/components/ForecastChart";
import { compareModels, fetchDemo, runForecast, runScenario } from "@/lib/api";
import type {
  BacktestMetric,
  DemoSummary,
  ForecastResponse,
  ScenarioResponse,
} from "@/types";

type ModelName = "naive" | "seasonal_naive" | "moving_average" | "holt_winters";

export default function HomePage() {
  const [demo, setDemo] = useState<DemoSummary | null>(null);
  const [forecast, setForecast] = useState<ForecastResponse | null>(null);
  const [scenario, setScenario] = useState<ScenarioResponse | null>(null);
  const [models, setModels] = useState<BacktestMetric[]>([]);
  const [model, setModel] = useState<ModelName>("holt_winters");
  const [shock, setShock] = useState(0.1);
  const [error, setError] = useState<string | null>(null);
  const [pending, startTransition] = useTransition();

  useEffect(() => {
    startTransition(async () => {
      try {
        const [d, f, c, s] = await Promise.all([
          fetchDemo(),
          runForecast({ model: "holt_winters", horizon_days: 28 }),
          compareModels(),
          runScenario({ demand_shock_pct: 0.1, current_stock: 120 }),
        ]);
        setDemo(d);
        setForecast(f);
        setModels(c.models);
        setScenario(s);
      } catch (e) {
        setError(e instanceof Error ? e.message : "Failed to load ForecastOps API");
      }
    });
  }, []);

  function refreshForecast(next: ModelName) {
    setModel(next);
    startTransition(async () => {
      try {
        setError(null);
        const f = await runForecast({ model: next, horizon_days: 28 });
        setForecast(f);
      } catch (e) {
        setError(e instanceof Error ? e.message : "Forecast failed");
      }
    });
  }

  function refreshScenario(nextShock: number) {
    setShock(nextShock);
    startTransition(async () => {
      try {
        setError(null);
        const s = await runScenario({
          demand_shock_pct: nextShock,
          current_stock: 120,
          model,
        });
        setScenario(s);
      } catch (e) {
        setError(e instanceof Error ? e.message : "Scenario failed");
      }
    });
  }

  return (
    <main>
      <section className="hero">
        <p className="muted">MVP lab · forecast cockpit · backtesting · scenarios</p>
        <h1 className="brand">ForecastOps</h1>
        <p className="lede">
          Previsão operacional com incerteza: baselines transparentes, backtesting
          temporal, fan chart e simulador &quot;e se&quot; para decisões de estoque e
          capacidade — com dados sintéticos.
        </p>
        <div className="notice">
          Caveat: lab de previsão operacional com dados sintéticos. Não é previsão
          financeira de produção nem automação de compra/investimento.
        </div>
      </section>

      {error ? (
        <div className="notice">
          API indisponível ({error}). Suba o backend em{" "}
          <code>apps/api</code> na porta 8000.
        </div>
      ) : null}

      <section className="panel">
        <h2>Demo dataset</h2>
        <div className="grid">
          <div className="kpi">
            <span>Rows</span>
            <strong>{demo?.rows ?? "—"}</strong>
          </div>
          <div className="kpi">
            <span>SKU</span>
            <strong>{demo?.sku ?? "—"}</strong>
          </div>
          <div className="kpi">
            <span>Start</span>
            <strong>{demo?.date_start ?? "—"}</strong>
          </div>
          <div className="kpi">
            <span>End</span>
            <strong>{demo?.date_end ?? "—"}</strong>
          </div>
        </div>
        <p className="muted" style={{ marginTop: "0.85rem" }}>
          {demo?.notice}
        </p>
      </section>

      <section className="panel">
        <h2>Forecast cockpit</h2>
        <div className="controls">
          <label>
            Model
            <select
              value={model}
              onChange={(e) => refreshForecast(e.target.value as ModelName)}
              disabled={pending}
            >
              <option value="naive">Naive</option>
              <option value="seasonal_naive">Seasonal naive</option>
              <option value="moving_average">Moving average</option>
              <option value="holt_winters">Holt-Winters</option>
            </select>
          </label>
          <button type="button" disabled={pending} onClick={() => refreshForecast(model)}>
            {pending ? "Running…" : "Run forecast"}
          </button>
        </div>
        {forecast ? <ForecastChart points={forecast.forecast} /> : null}
        {forecast ? (
          <div className="grid" style={{ marginTop: "1rem" }}>
            <div className="kpi">
              <span>MAE</span>
              <strong>{forecast.backtest.mae}</strong>
            </div>
            <div className="kpi">
              <span>MAPE %</span>
              <strong>{forecast.backtest.mape}</strong>
            </div>
            <div className="kpi">
              <span>Coverage</span>
              <strong>{(forecast.backtest.coverage * 100).toFixed(0)}%</strong>
            </div>
            <div className="kpi">
              <span>Folds</span>
              <strong>{forecast.backtest.folds}</strong>
            </div>
          </div>
        ) : null}
      </section>

      <section className="panel">
        <h2>Model comparison</h2>
        <table>
          <thead>
            <tr>
              <th>Model</th>
              <th>MAE</th>
              <th>MAPE</th>
              <th>RMSE</th>
              <th>Coverage</th>
            </tr>
          </thead>
          <tbody>
            {models.map((m) => (
              <tr key={m.model}>
                <td>{m.model}</td>
                <td>{m.mae}</td>
                <td>{m.mape}</td>
                <td>{m.rmse}</td>
                <td>{(m.coverage * 100).toFixed(0)}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="panel">
        <h2>Scenario simulator</h2>
        <div className="controls">
          <label>
            Demand shock
            <input
              type="number"
              step="0.05"
              min={-0.5}
              max={0.8}
              value={shock}
              onChange={(e) => refreshScenario(Number(e.target.value))}
              disabled={pending}
            />
          </label>
        </div>
        {scenario ? (
          <>
            <div className="grid">
              <div className="kpi">
                <span>Demand 28d</span>
                <strong>{scenario.expected_demand_28d}</strong>
              </div>
              <div className="kpi">
                <span>Stockout risk</span>
                <strong>{(scenario.stockout_risk * 100).toFixed(0)}%</strong>
              </div>
              <div className="kpi">
                <span>Order qty</span>
                <strong>{scenario.recommended_order_qty}</strong>
              </div>
              <div className="kpi">
                <span>Days of cover</span>
                <strong>{scenario.days_of_cover}</strong>
              </div>
            </div>
            <ul className="clean" style={{ marginTop: "1rem" }}>
              {scenario.decision_cards.map((c) => (
                <li key={c}>{c}</li>
              ))}
            </ul>
          </>
        ) : null}
      </section>

      <section className="panel">
        <h2>Action plan</h2>
        <ul className="clean">
          {(forecast?.action_plan ?? []).map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
        <div className="notice">{forecast?.disclaimer}</div>
      </section>
    </main>
  );
}
