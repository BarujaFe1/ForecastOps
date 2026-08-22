"use client";

import Link from "next/link";
import { useMemo } from "react";

type Props = {
  staticMode: boolean;
  activeHref?: string;
};

const NAV_ITEMS = [
  { href: "/", label: "Home" },
  { href: "/decision", label: "Decision Engine" },
];

export function Topbar({ staticMode, activeHref }: Props) {
  const badge = useMemo(
    () => (
      <span className={`mode-badge ${staticMode ? "static" : "live"}`}>
        {staticMode ? "Static lab" : "API mode"}
      </span>
    ),
    [staticMode],
  );

  return (
    <header className="topbar">
      <div className="topbar-inner">
        <Link className="logo" href="/">
          ForecastOps
        </Link>
        <nav aria-label="Primary">
          {NAV_ITEMS.map((item) => {
            const isActive = activeHref === item.href;
            return isActive ? (
              <span key={item.href} aria-current="page" style={{ color: "#e8f7f2" }}>
                {item.label}
              </span>
            ) : (
              <Link key={item.href} href={item.href}>
                {item.label}
              </Link>
            );
          })}
        </nav>
        {badge}
      </div>
    </header>
  );
}
