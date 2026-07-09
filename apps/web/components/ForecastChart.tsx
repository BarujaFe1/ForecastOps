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
    lower: p.yhat_lower,
    upper: p.yhat_upper,
    band: p.yhat_upper - p.yhat_lower,
  }));

  return (
    <div className="chart-wrap">
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart data={data}>
          <CartesianGrid stroke="rgba(61,206,176,0.12)" strokeDasharray="3 3" />
          <XAxis dataKey="date" stroke="#8fb3a8" tick={{ fontSize: 11 }} />
          <YAxis stroke="#8fb3a8" tick={{ fontSize: 11 }} />
          <Tooltip
            contentStyle={{
              background: "#0d2233",
              border: "1px solid rgba(61,206,176,0.25)",
              borderRadius: 10,
            }}
          />
          <Area
            type="monotone"
            dataKey="upper"
            stroke="none"
            fill="rgba(61,206,176,0.18)"
            name="Upper"
          />
          <Area
            type="monotone"
            dataKey="lower"
            stroke="none"
            fill="rgba(7,19,31,0.9)"
            name="Lower"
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
