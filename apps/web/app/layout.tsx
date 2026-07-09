import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ForecastOps — Operational Forecasting Simulator",
  description:
    "Forecast demand with uncertainty, backtesting and what-if scenarios for inventory decisions.",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="pt-BR">
      <body>{children}</body>
    </html>
  );
}
