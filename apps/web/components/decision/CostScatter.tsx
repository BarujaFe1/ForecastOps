"use client";

import {
  ReferenceLine,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
  CartesianGrid,
} from "recharts";
import type { DecisionCompare } from "@/types/decision";

type Props = {
  data: DecisionCompare;
};

type Point = {
  model: string;
  rmse: number;
  total_cost: number;
  winnerRole: string;
};

export function CostScatter({ data }: Props) {
  const points: Point[] = data.scores.map((row) => ({
    model: row.model,
    rmse: row.rmse,
    total_cost: row.total_cost,
    winnerRole:
      row.model === data.accuracy_winner && row.model === data.cost_winner
        ? "both"
        : row.model === data.accuracy_winner
          ? "accuracy"
          : row.model === data.cost_winner
            ? "cost"
            : "none",
  }));
  const accPoint = points.find((p) => p.model === data.accuracy_winner);
  const costPoint = points.find((p) => p.model === data.cost_winner);

  return (
    <div className="chart-wrap" style={{ height: 320 }}>
      <ResponsiveContainer width="100%" height="100%">
        <ScatterChart margin={{ top: 16, right: 24, bottom: 24, left: 8 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(61,206,176,0.15)" />
          <XAxis
            type="number"
            dataKey="rmse"
            name="RMSE"
            stroke="#8fb3a8"
            label={{ value: "RMSE (lower is better) →", position: "insideBottom", offset: -14, fill: "#8fb3a8", fontSize: 12 }}
          />
          <YAxis
            type="number"
            dataKey="total_cost"
            name="Total cost"
            stroke="#8fb3a8"
            width={72}
            label={{ value: "operational cost →", angle: -90, position: "insideLeft", fill: "#8fb3a8", fontSize: 12 }}
          />
          <ZAxis range={[140, 140]} />
          <Tooltip
            cursor={{ strokeDasharray: "3 3" }}
            contentStyle={{ background: "#0d2233", border: "1px solid rgba(61,206,176,0.35)", borderRadius: 10 }}
            labelFormatter={() => ""}
            formatter={(value, name) => [value, name]}
          />
          {accPoint ? (
            <ReferenceLine x={accPoint.rmse} stroke="#3dceb0" strokeDasharray="4 4" label={{ value: "RMSE winner", fill: "#3dceb0", fontSize: 11, position: "top" }} />
          ) : null}
          {costPoint ? (
            <ReferenceLine y={costPoint.total_cost} stroke="#f0b429" strokeDasharray="4 4" label={{ value: "cost winner", fill: "#f0b429", fontSize: 11, position: "right" }} />
          ) : null}
          <Scatter
            name="Models"
            data={points.map((p) => ({
              ...p,
              fill:
                p.winnerRole === "accuracy"
                  ? "#3dceb0"
                  : p.winnerRole === "cost"
                    ? "#f0b429"
                    : "#5f86a6",
            }))}
          >
            <Tooltip
              cursor={{ strokeDasharray: "3 3" }}
              contentStyle={{ background: "#0d2233", border: "1px solid rgba(61,206,176,0.35)", borderRadius: 10 }}
              formatter={(value, name) => [String(value), String(name)]}
              labelFormatter={() => ""}
            />
          </Scatter>
        </ScatterChart>
      </ResponsiveContainer>
    </div>
  );
}
