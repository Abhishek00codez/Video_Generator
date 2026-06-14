const backendUrl = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://127.0.0.1:8000';

/** @type {import('next').NextConfig} */
const nextConfig = {
  async rewrites() {
    return [
      {
        source: '/output/:path*',
        destination: `${backendUrl}/output/:path*`,
      },
    ];
  },
};

export default nextConfig;
