import type { NextConfig } from "next";

const isGhPages = process.env.GITHUB_PAGES === "1";

const nextConfig: NextConfig = {
  reactStrictMode: true,
  output: "export",
  images: { unoptimized: true },
  trailingSlash: true,
  ...(isGhPages
    ? {
        basePath: "/ForecastOps",
        assetPrefix: "/ForecastOps/",
        env: { NEXT_PUBLIC_ASSET_PREFIX: "/ForecastOps" },
      }
    : {}),
};

export default nextConfig;
