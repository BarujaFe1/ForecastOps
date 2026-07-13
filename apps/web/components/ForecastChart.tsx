"use client";

import {
  Area,
  CartesianGrid,
  ComposedChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { PointForecast } from "@/types";

type Props = {
  points: PointForecast[];
};

export function ForecastChart({ points }: Props) {
  const data = points.map((p) => ({
    date: p.date.slice(5),
    yhat: p.yhat,
    // Recharts band trick: base + span stacked areas
    bandBase: p.yhat_lower,
    bandSpan: Math.max(0, p.yhat_upper - p.yhat_lower),
    lower: p.yhat_lower,
    upper: p.yhat_upper,
  }));

  return (
    <div className="chart-wrap" role="img" aria-label="Forecast fan chart with uncertainty band">
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
          <CartesianGrid stroke="rgba(61,206,176,0.12)" strokeDasharray="3 3" />
          <XAxis dataKey="date" stroke="#8fb3a8" tick={{ fontSize: 11 }} />
          <YAxis stroke="#8fb3a8" tick={{ fontSize: 11 }} width={42} />
          <Tooltip
            contentStyle={{
              background: "#0d2233",
              border: "1px solid rgba(61,206,176,0.25)",
              borderRadius: 10,
            }}
            formatter={(value: number, name: string) => {
              if (name === "bandBase" || name === "bandSpan") return [null, null];
              return [value, name];
            }}
            labelFormatter={(label) => `Day ${label}`}
          />
          <Area
            type="monotone"
            dataKey="bandBase"
            stackId="band"
            stroke="none"
            fill="transparent"
            isAnimationActive={false}
          />
          <Area
            type="monotone"
            dataKey="bandSpan"
            stackId="band"
            stroke="none"
            fill="rgba(61,206,176,0.22)"
            name="80% interval"
            isAnimationActive={false}
          />
          <Line
            type="monotone"
            dataKey="yhat"
            stroke="#3dceb0"
            strokeWidth={2.5}
            dot={false}
            name="Forecast"
          />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
