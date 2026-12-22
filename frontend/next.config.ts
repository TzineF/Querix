import type { NextConfig } from "next";

// NEXT_PUBLIC_ values are fixed at build time. Without this check, a hosted
// build with no API URL succeeds but every feature calls localhost.
if (
  process.env.VERCEL &&
  !/^https:\/\//.test(process.env.NEXT_PUBLIC_API_URL ?? "")
) {
  throw new Error(
    "Set NEXT_PUBLIC_API_URL to the backend's https:// URL, then redeploy."
  );
}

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