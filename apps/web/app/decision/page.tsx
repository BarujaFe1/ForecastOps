"use client";

import { useEffect, useMemo, useState, useTransition } from "react";
import { CostScatter } from "@/components/decision/CostScatter";
import { DualRankingTable } from "@/components/decision/DualRankingTable";
import { MemoCard } from "@/components/decision/MemoCard";
import { SensitivityPanel } from "@/components/decision/SensitivityPanel";
import { Topbar } from "@/components/Topbar";
import {
  buildLocalMemo,
  fetchDecisionCompare,
  postSensitivity,
  rescoreLocally,
} from "@/lib/decision";
import { isStaticDemoMode } from "@/lib/api";
import type {
  DecisionCompare,
  DecisionCostOverrides,
} from "@/types/decision";

function Skeleton({ label }: { label: string }) {
  return (
    <div className="skeleton" aria-busy="true" aria-label={label}>
      <div className="skeleton-bar" />
      <div className="skeleton-bar short" />
      <div className="skeleton-bar" />
    </div>
  );
}

export default function DecisionPage() {
  const [base, setBase] = useState<DecisionCompare | null>(null);
  const [current, setCurrent] = useState<DecisionCompare | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [pending, startTransition] = useTransition();
  const [loaded, setLoaded] = useState(false);
  const staticMode = useMemo(() => isStaticDemoMode(), []);

  useEffect(() => {
    startTransition(async () => {
      try {
        const data = await fetchDecisionCompare();
        setBase(data);
        setCurrent(data);
        setLoaded(true);
      } catch (e) {
        setError(e instanceof Error ? e.message : "Failed to load decision data");
        setLoaded(true);
      }
    });
  }, []);

  function applyOverrides(patch: DecisionCostOverrides) {
    if (!base) return;
    startTransition(async () => {
      setError(null);
      const next: DecisionCostOverrides = {
        stockout_cost_per_unit:
          patch.stockout_cost_per_unit ?? base.policy.stockout_cost_per_unit,
        holding_cost_per_unit_day:
          patch.holding_cost_per_unit_day ?? base.policy.holding_cost_per_unit_day,
        waste_cost_per_unit: patch.waste_cost_per_unit ?? base.policy.waste_cost_per_unit,
      };
      const remote = await postSensitivity(next);
      setCurrent(remote ? remote : rescoreLocally(base, next));
    });
  }

  const memo = useMemo(
    () => (current ? buildLocalMemo(current) : null),
    [current],
  );

  return (
    <>
      <Topbar staticMode={staticMode} activeHref="/decision" />
      <main id="top">
        <section className="hero">
          <p className="eyebrow">Decision engine · dual ranking · policy sensitivity</p>
          <h1 className="brand">Which forecast actually costs less?</h1>
          <p className="lede">
            The same backtested models, scored twice: once by statistical accuracy,
            once by the operational cost their prediction intervals induce —
            stockouts, holding and waste under an explicit inventory policy.
          </p>
          <div className="notice" role="note">
            <strong>Caveat:</strong> synthetic golden scenario. Costs are scenario
            economics, not a claim about any real business.
          </div>
        </section>

        {error ? (
          <div className="error-banner" role="alert">
            {error}
          </div>
        ) : null}

        {!loaded ? (
          <section className="panel">
            <Skeleton label="Loading decision engine" />
          </section>
        ) : current ? (
          <>
            {current.inverted ? (
              <section className="panel inversion-banner" aria-live="polite">
                <h2>Golden counterexample</h2>
                <p className="insight">
                  <strong>{current.accuracy_winner}</strong> wins on RMSE — and is the{" "}
                  <strong>most expensive model to operate</strong>. Under this policy,{" "}
                  <strong>{current.cost_winner}</strong> does the same job for less money.
                </p>
                <p className="muted">
                  Point accuracy rewarded the calendar-tracking model; the decision layer
                  punished its lean buffers during promo spikes.
                </p>
              </section>
            ) : (
              <section className="panel">
                <p className="insight">
                  Under the current cost sliders both rankings agree on{" "}
                  <strong>{current.cost_winner}</strong>. Move a slider to see when they split.
                </p>
              </section>
            )}

            <section className="panel" id="ranking">
              <div className="panel-head">
                <h2>Dual ranking — accuracy vs operational cost</h2>
                <p className="muted">
                  Same backtest folds; cost simulated day-by-day with the policy below.
                </p>
              </div>
              <DualRankingTable
                scores={current.scores}
                rankingByAccuracy={current.ranking_by_accuracy}
                rankingByCost={current.ranking_by_cost}
                accuracyWinner={current.accuracy_winner}
                costWinner={current.cost_winner}
              />
            </section>

            <section className="panel" id="pareto">
              <div className="panel-head">
                <h2>Trade-off map — RMSE vs total cost</h2>
                <p className="muted">
                  Bottom-right is good: cheap and accurate. Distance between the two
                  reference lines is the counterexample.
                </p>
              </div>
              <CostScatter data={current} />
            </section>

            <section className="panel" id="sensitivity">
              <div className="panel-head">
                <h2>Policy sensitivity — move the economics, flip the winner</h2>
                <p className="muted">
                  Order decisions stay fixed; unit prices re-score every model&apos;s
                  simulated quantities (exact linear re-scoring).
                </p>
              </div>
              <SensitivityPanel data={current} onChange={applyOverrides} disabled={pending} />
              <div className="grid">
                <div className="kpi">
                  <span>Accuracy winner now</span>
                  <strong>{current.accuracy_winner}</strong>
                </div>
                <div className="kpi">
                  <span>Cost winner now</span>
                  <strong>{current.cost_winner}</strong>
                </div>
                <div className="kpi">
                  <span>Rankings disagree?</span>
                  <strong>{current.inverted ? "Yes — inverted" : "No"}</strong>
                </div>
                <div className="kpi">
                  <span>Pending</span>
                  <strong>{pending ? "recalculating…" : "idle"}</strong>
                </div>
              </div>
            </section>

            {memo ? (
              <section className="panel" id="memo">
                <div className="panel-head">
                  <h2>Decision memo</h2>
                </div>
                <MemoCard memo={memo} />
              </section>
            ) : null}

            <section className="panel" id="limits">
              <div className="panel-head">
                <h2>Method &amp; limits</h2>
              </div>
              <ul className="story">
                <li>
                  Rolling-origin backtests (8 folds) score each model out-of-sample;
                  quantile bands come from pooled signed residuals of those same folds.
                </li>
                <li>
                  A periodic-review order-up-to policy converts each fold&apos;s predictive
                  distribution into orders; simulation uses lost-sales semantics and
                  expiry-based waste.
                </li>
                <li>
                  Sensitivity re-prices fixed simulated quantities — it shows how rankings
                  react to economics, it does not re-optimize orders.
                </li>
                <li>Synthetic fixture only; no real business is being modeled.</li>
              </ul>
            </section>
          </>
        ) : null}
      </main>
      <footer className="footer">
        ForecastOps decision engine — deterministic synthetic demo. Read the caveats;
        never automate purchases from this screen.
      </footer>
    </>
  );
}
