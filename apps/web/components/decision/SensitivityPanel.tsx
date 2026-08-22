"use client";

import type { DecisionCompare, DecisionCostOverrides } from "@/types/decision";

type Props = {
  data: DecisionCompare;
  onChange: (patch: DecisionCostOverrides) => void;
  disabled?: boolean;
};

export function SensitivityPanel({ data, onChange, disabled }: Props) {
  const p = data.policy;
  return (
    <div className="controls" style={{ alignItems: "start" }}>
      <label>
        Stockout cost / unit: <strong>{p.stockout_cost_per_unit.toFixed(2)}</strong>
        <input
          type="range"
          min={0}
          max={20}
          step={0.5}
          value={p.stockout_cost_per_unit}
          disabled={disabled}
          onChange={(e) => onChange({ stockout_cost_per_unit: Number(e.target.value) })}
        />
        <span className="muted">Raise it: lean models get punished, ranking flips.</span>
      </label>
      <label>
        Holding cost / unit·day: <strong>{p.holding_cost_per_unit_day.toFixed(2)}</strong>
        <input
          type="range"
          min={0}
          max={2}
          step={0.05}
          value={p.holding_cost_per_unit_day}
          disabled={disabled}
          onChange={(e) =>
            onChange({ holding_cost_per_unit_day: Number(e.target.value) })
          }
        />
        <span className="muted">Raise it: fat buffers get punished.</span>
      </label>
      <label>
        Waste cost / unit: <strong>{p.waste_cost_per_unit.toFixed(2)}</strong>
        <input
          type="range"
          min={0}
          max={10}
          step={0.25}
          value={p.waste_cost_per_unit}
          disabled={disabled}
          onChange={(e) => onChange({ waste_cost_per_unit: Number(e.target.value) })}
        />
        <span className="muted">Perishability penalty on expired stock.</span>
      </label>
    </div>
  );
}
