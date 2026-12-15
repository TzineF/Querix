import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",

  cacheComponents: true,

  async redirects() {
    return [
      {
        source: "/",
        destination: "/ask",
        permanent: false,
      },
    ];
  },
};

export default nextConfig;