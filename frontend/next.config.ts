import type { NextConfig } from "next";

// Uygulama büyüdükçe eklenecek ayarlar bu dosyada merkezi olarak tutulacaktır.
const nextConfig: NextConfig = {
  reactStrictMode: true,
  async rewrites() {
    const serverApiBaseUrl = process.env.NEXT_SERVER_API_BASE_URL ?? "http://localhost:8000/api/v1";
    return [
      {
        source: "/api/v1/:path*",
        destination: `${serverApiBaseUrl}/:path*`,
      },
    ];
  },
};

export default nextConfig;
