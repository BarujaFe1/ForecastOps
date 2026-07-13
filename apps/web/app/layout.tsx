import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ForecastOps — Operational Forecasting Lab",
  description:
    "Baselines, temporal backtesting, uncertainty fan charts and inventory what-ifs on synthetic demand. Not production financial forecasting.",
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
