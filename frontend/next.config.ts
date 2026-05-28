import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Allow network access during dev from LAN (e.g., 192.168.x.x phones/tablets)
  allowedDevOrigins: ["192.168.0.219"],
};

export default nextConfig;
