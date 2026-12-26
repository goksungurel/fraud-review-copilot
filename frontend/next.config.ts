import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  /* config options here */
  // Bu dashboard tamamen client-side fetch ile dinamik veri gosteriyor;
  // deneysel Cache Components/PPR statik prerender beklentisiyle catisiyor.
  cacheComponents: false,
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
