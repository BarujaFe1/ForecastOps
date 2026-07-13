"use client";

import { useEffect, useMemo, useState, useTransition } from "react";
import { ForecastChart } from "@/components/ForecastChart";
import {
  compareModels,
  fetchDemo,
  isStaticDemoMode,
  runForecast,
  runScenario,
  type ModelName,
} from "@/lib/api";
import type {
  BacktestMetric,
  DemoSummary,
  ForecastResponse,
  ScenarioResponse,
} from "@/types";

const MODEL_LABELS: Record<ModelName, string> = {
  naive: "Naive",
  seasonal_naive: "Seasonal naive",
  moving_average: "Moving average (14d)",
  holt_winters: "Holt-Winters (weekly)",
};

function Skeleton({ label }: { label: string }) {
  return (
    <div className="skeleton" aria-busy="true" aria-label={label}>
      <div className="skeleton-bar" />
      <div className="skeleton-bar short" />
      <div className="skeleton-bar" />
    </div>
  );
}

export default function HomePage() {
  const [demo, setDemo] = useState<DemoSummary | null>(null);
  const [forecast, setForecast] = useState<ForecastResponse | null>(null);
  const [scenario, setScenario] = useState<ScenarioResponse | null>(null);
  const [models, setModels] = useState<BacktestMetric[]>([]);
  const [model, setModel] = useState<ModelName>("holt_winters");
  const [shock, setShock] = useState(0.1);
  const [shockDraft, setShockDraft] = useState("0.10");
  const [error, setError] = useState<string | null>(null);
  const [pending, startTransition] = useTransition();
  const [loaded, setLoaded] = useState(false);
  const staticMode = useMemo(() => isStaticDemoMode(), []);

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
        setLoaded(true);
      } catch (e) {
        setError(e instanceof Error ? e.message : "Failed to load ForecastOps");
        setLoaded(true);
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

  function applyShock(raw: string) {
    const parsed = Number(raw);
    if (!Number.isFinite(parsed)) {
      setError("Demand shock must be a number between -0.5 and 0.8");
      return;
    }
    const clamped = Math.max(-0.5, Math.min(0.8, parsed));
    setShock(clamped);
    setShockDraft(clamped.toFixed(2));
    startTransition(async () => {
      try {
        setError(null);
        const s = await runScenario({
          demand_shock_pct: clamped,
          current_stock: 120,
          model,
        });
        setScenario(s);
      } catch (e) {
        setError(e instanceof Error ? e.message : "Scenario failed");
      }
    });
  }

  const bestModel = useMemo(() => {
    if (!models.length) return null;
    return [...models].sort((a, b) => a.mae - b.mae)[0];
  }, [models]);

  return (
    <>
      <header className="topbar">
        <div className="topbar-inner">
          <a className="logo" href="#top">
            ForecastOps
          </a>
          <nav aria-label="Primary">
            <a href="#cockpit">Cockpit</a>
            <a href="#backtest">Backtest</a>
            <a href="#scenario">Scenario</a>
            <a href="#methodology">Methodology</a>
          </nav>
          <span className={`mode-badge ${staticMode ? "static" : "live"}`}>
            {staticMode ? "Static lab" : "API mode"}
          </span>
        </div>
      </header>

      <main id="top">
        <section className="hero">
          <p className="eyebrow">MVP lab · temporal validation · decision support</p>
          <h1 className="brand">ForecastOps</h1>
          <p className="lede">
            Operational forecasting with uncertainty: transparent baselines,
            temporal backtesting, interval fan charts and inventory what-ifs on
            synthetic demand.
          </p>
          <div className="notice" role="note">
            <strong>Caveat:</strong> synthetic operational lab — not production
            financial forecasting, and not unattended purchase automation.
          </div>
        </section>

        {error ? (
          <div className="error-banner" role="alert">
            {error}
          </div>
        ) : null}

        <section className="panel" aria-labelledby="demo-heading">
          <div className="panel-head">
            <h2 id="demo-heading">Demo dataset</h2>
            <p className="muted">365 synthetic daily observations for one SKU.</p>
          </div>
          {!loaded ? (
            <Skeleton label="Loading demo KPIs" />
          ) : (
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
          )}
        </section>

        <section className="panel" id="cockpit" aria-labelledby="cockpit-heading">
          <div className="panel-head">
            <h2 id="cockpit-heading">Forecast cockpit</h2>
            <p className="muted">
              Choose a baseline, inspect the fan chart, then read backtest metrics
              before trusting the curve.
            </p>
          </div>
          <div className="controls">
            <label htmlFor="model-select">
              Model
              <select
                id="model-select"
                value={model}
                onChange={(e) => refreshForecast(e.target.value as ModelName)}
                disabled={pending}
              >
                {(Object.keys(MODEL_LABELS) as ModelName[]).map((key) => (
                  <option key={key} value={key}>
                    {MODEL_LABELS[key]}
                  </option>
                ))}
              </select>
            </label>
            <button
              type="button"
              disabled={pending}
              onClick={() => refreshForecast(model)}
            >
              {pending ? "Running…" : "Run forecast"}
            </button>
          </div>
          {!forecast ? (
            <Skeleton label="Loading forecast chart" />
          ) : (
            <>
              <ForecastChart points={forecast.forecast} />
              <div className="grid" style={{ marginTop: "1rem" }}>
                <div className="kpi">
                  <span title="Mean Absolute Error">MAE</span>
                  <strong>{forecast.backtest.mae}</strong>
                </div>
                <div className="kpi">
                  <span title="Mean Absolute Percentage Error">MAPE %</span>
                  <strong>{forecast.backtest.mape}</strong>
                </div>
                <div className="kpi">
                  <span title="Share of actuals inside the predicted interval">
                    Coverage
                  </span>
                  <strong>{(forecast.backtest.coverage * 100).toFixed(0)}%</strong>
                </div>
                <div className="kpi">
                  <span>Folds</span>
                  <strong>{forecast.backtest.folds}</strong>
                </div>
              </div>
            </>
          )}
        </section>

        <section className="panel" id="backtest" aria-labelledby="backtest-heading">
          <div className="panel-head">
            <h2 id="backtest-heading">Model comparison</h2>
            <p className="muted">
              Rolling temporal folds — never shuffled. Lower MAE wins for this demo
              SKU, not for every business.
            </p>
          </div>
          {!models.length ? (
            <Skeleton label="Loading model comparison" />
          ) : (
            <>
              {bestModel ? (
                <p className="insight">
                  Lowest MAE on this seed: <strong>{MODEL_LABELS[bestModel.model as ModelName] ?? bestModel.model}</strong>{" "}
                  (MAE {bestModel.mae}, coverage {(bestModel.coverage * 100).toFixed(0)}%).
                </p>
              ) : null}
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th scope="col">Model</th>
                      <th scope="col">MAE</th>
                      <th scope="col">MAPE</th>
                      <th scope="col">RMSE</th>
                      <th scope="col">Coverage</th>
                    </tr>
                  </thead>
                  <tbody>
                    {models.map((m) => (
                      <tr
                        key={m.model}
                        className={bestModel?.model === m.model ? "is-best" : undefined}
                      >
                        <td>{MODEL_LABELS[m.model as ModelName] ?? m.model}</td>
                        <td>{m.mae}</td>
                        <td>{m.mape}</td>
                        <td>{m.rmse}</td>
                        <td>{(m.coverage * 100).toFixed(0)}%</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </section>

        <section className="panel" id="scenario" aria-labelledby="scenario-heading">
          <div className="panel-head">
            <h2 id="scenario-heading">Scenario simulator</h2>
            <p className="muted">
              Stress demand, then read order quantity, stockout risk and days of
              cover as decision cards — still human-reviewed.
            </p>
          </div>
          <div className="controls">
            <label htmlFor="shock-input">
              Demand shock (−0.5 to 0.8)
              <input
                id="shock-input"
                type="number"
                step="0.05"
                min={-0.5}
                max={0.8}
                value={shockDraft}
                onChange={(e) => setShockDraft(e.target.value)}
                onBlur={() => applyShock(shockDraft)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") applyShock(shockDraft);
                }}
                disabled={pending}
              />
            </label>
            <button type="button" disabled={pending} onClick={() => applyShock(shockDraft)}>
              Apply shock ({(shock * 100).toFixed(0)}%)
            </button>
          </div>
          {!scenario ? (
            <Skeleton label="Loading scenario" />
          ) : (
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
          )}
        </section>

        <section className="panel" aria-labelledby="action-heading">
          <h2 id="action-heading">Action plan</h2>
          <ul className="clean">
            {(forecast?.action_plan ?? []).map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
          {forecast?.limitations?.length ? (
            <>
              <h3 className="subhead">Limitations</h3>
              <ul className="clean">
                {forecast.limitations.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </>
          ) : null}
          <div className="notice">{forecast?.disclaimer}</div>
        </section>

        <section className="panel" id="methodology" aria-labelledby="method-heading">
          <h2 id="method-heading">Methodology (interview-ready)</h2>
          <ol className="story">
            <li>Regularize daily sales and keep time order intact.</li>
            <li>Fit transparent baselines before any complex model.</li>
            <li>Score with rolling temporal folds (MAE, MAPE, RMSE, coverage).</li>
            <li>Communicate uncertainty with a horizon-widening interval.</li>
            <li>Translate forecast into inventory what-if cards with explicit limits.</li>
          </ol>
          <p className="muted">
            Deep dive: <code>docs/methodology.md</code> · architecture:{" "}
            <code>docs/ARCHITECTURE.md</code>
          </p>
        </section>
      </main>

      <footer className="footer">
        <p>
          Built by Felipe Alirio Baruja ·{" "}
          <a href="https://github.com/BarujaFe1/ForecastOps">GitHub</a> ·{" "}
          <a href="https://barujafe.vercel.app">Portfolio</a>
        </p>
      </footer>
    </>
  );
}
