import type { NextConfig } from "next";

/**
 * FastAPI Backend 주소 (서버 전용, 클라이언트 번들에 포함되지 않음)
 * - BACKEND_URL 환경 변수가 있으면 우선 사용
 * - 개발: 로컬 FastAPI / 운영(Vercel 등): 배포된 FastAPI
 *   (운영 서버에서 127.0.0.1은 Vercel 자신을 가리키므로 사용할 수 없음)
 */
const backendUrl = (
    process.env.BACKEND_URL ??
    (process.env.NODE_ENV === "production" ? "https://api.shomnu.com" : "http://127.0.0.1:8000")
).replace(/\/+$/, "");

/**
 * Next.js 환경 설정
 */
const nextConfig: NextConfig = {
    /**
     * FastAPI Backend Proxy
     */
    async rewrites() {
        return [
            {
                source: "/api/:path*",
                destination: `${backendUrl}/:path*`,
            },
        ];
    },
};

export default nextConfig;
