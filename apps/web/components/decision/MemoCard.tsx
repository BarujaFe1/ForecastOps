"use client";

import type { DecisionMemo } from "@/types/decision";

export function MemoCard({ memo }: { memo: DecisionMemo }) {
  return (
    <div>
      <div className="insight">
        <strong>Accuracy winner:</strong> {memo.accuracy_winner} ·{" "}
        <strong>Operational-cost winner:</strong> {memo.cost_winner}
      </div>
      <p className="lede" style={{ margin: "0.6rem 0" }}>
        {memo.recommendation}
      </p>
      <ul className="clean">
        {memo.key_numbers.map((k) => (
          <li key={k}>{k}</li>
        ))}
      </ul>
      {memo.caveats.length ? (
        <div className="notice" style={{ marginTop: "0.9rem" }}>
          <ul className="clean" style={{ paddingLeft: "1rem" }}>
            {memo.caveats.map((c) => (
              <li key={c}>{c}</li>
            ))}
          </ul>
        </div>
      ) : null}
    </div>
  );
}
