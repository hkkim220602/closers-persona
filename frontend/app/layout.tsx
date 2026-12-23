import type { Metadata } from "next";
import type { ReactNode } from "react";

import DevStyleReloader from "@/components/style/dev-style-reloader";

import "@/styles/tailwind.css";

/**
 * 페이지 메타데이터 설정
 */
export const metadata: Metadata = {
    title: "SHOMNU | AI FRONTIER",

    // 파비콘: public/images/favicon
    icons: {
        icon: [
            { url: "/images/favicon/favicon-16x16.png", sizes: "16x16", type: "image/png" },
            { url: "/images/favicon/favicon-32x32.png", sizes: "32x32", type: "image/png" },
            { url: "/images/favicon/favicon-48x48.png", sizes: "48x48", type: "image/png" },
            { url: "/images/favicon/android-chrome-192x192.png", sizes: "192x192", type: "image/png" },
        ],
        apple: [{ url: "/images/favicon/apple-touch-icon.png", sizes: "180x180", type: "image/png" }],
    },
};

/**
 * RootLayout Props
 */
type RootLayoutProps = Readonly<{
    children: ReactNode;
}>;

/**
 * SHOMNU Root Layout
 */
export default function RootLayout({ children }: RootLayoutProps) {
    // 개발 환경 여부
    const isDev = process.env.NODE_ENV === "development";

    return (
        <html lang="ko">
            <head>
                {/* PostCSS 원본 Source Map 보존을 위한 직접 로딩 */}
                {/* eslint-disable-next-line @next/next/no-css-tags */}
                <link id="shomnu-global-style" rel="stylesheet" href="/styles/global.css" />
            </head>

            <body>
                {children}

                {/* 개발 환경에서만 스타일 자동 갱신 */}
                {isDev && <DevStyleReloader />}
            </body>
        </html>
    );
}
