"use client";

import type { DecisionScoreRow } from "@/types/decision";

type Props = {
  scores: DecisionScoreRow[];
  rankingByAccuracy: string[];
  rankingByCost: string[];
  accuracyWinner: string;
  costWinner: string;
};

function rankOf(ranking: string[], model: string): number {
  return ranking.indexOf(model) + 1;
}

export function DualRankingTable({
  scores,
  rankingByAccuracy,
  rankingByCost,
  accuracyWinner,
  costWinner,
}: Props) {
  const rows = [...scores].sort((a, b) => a.rmse - b.rmse);
  const maxCost = Math.max(...scores.map((s) => s.total_cost), 1);

  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Model</th>
            <th>Accuracy rank</th>
            <th>RMSE</th>
            <th>MASE</th>
            <th>Coverage</th>
            <th>Cost rank</th>
            <th>Total cost</th>
            <th>Stockout units</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => {
            const isAccuracyWinner = row.model === accuracyWinner;
            const isCostWinner = row.model === costWinner;
            return (
              <tr key={row.model} className={isCostWinner ? "is-best" : undefined}>
                <td>
                  {row.model}
                  {isAccuracyWinner ? (
                    <span className="rank-pill accuracy" title="Lowest RMSE">
                      best RMSE
                    </span>
                  ) : null}
                  {isCostWinner ? (
                    <span className="rank-pill cost" title="Lowest operational cost">
                      best cost
                    </span>
                  ) : null}
                </td>
                <td>#{rankOf(rankingByAccuracy, row.model)}</td>
                <td>{row.rmse}</td>
                <td>{row.mase}</td>
                <td>{(row.interval_coverage * 100).toFixed(0)}%</td>
                <td>#{rankOf(rankingByCost, row.model)}</td>
                <td>
                  <span
                    className="cost-bar"
                    aria-hidden
                    style={{ width: `${(row.total_cost / maxCost) * 100}%` }}
                  />
                  {row.total_cost.toFixed(0)}
                </td>
                <td>{row.stockout_units.toFixed(0)}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
