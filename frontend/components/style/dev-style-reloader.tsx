"use client";

import { useEffect } from "react";

/**
 * SHOMNU Development Style Reloader
 *
 * - 개발 환경 전용
 * - PostCSS 컴파일 결과 변경 감지
 * - 페이지 새로고침 없이 CSS 갱신
 */
export default function DevStyleReloader() {
    useEffect(() => {
        if (process.env.NODE_ENV !== "development") {
            return;
        }

        const styleUrl = "/styles/global.css";

        let previousCss: string | null = null;
        let isChecking = false;
        let isDisposed = false;

        /**
         * CSS 파일 변경 감지
         */
        const checkStyles = async () => {
            if (isChecking || isDisposed) {
                return;
            }

            isChecking = true;

            try {
                const response = await fetch(styleUrl, {
                    cache: "no-store",
                });

                if (!response.ok) {
                    return;
                }

                const currentCss = await response.text();

                if (isDisposed) {
                    return;
                }

                // 최초 실행 시 기준 CSS 저장
                if (previousCss === null) {
                    previousCss = currentCss;

                    return;
                }

                // CSS 변경 사항이 없으면 종료
                if (previousCss === currentCss) {
                    return;
                }

                const currentLink = document.getElementById("shomnu-global-style") as HTMLLinkElement | null;

                if (!currentLink) {
                    return;
                }

                // 신규 스타일시트 생성
                const nextLink = currentLink.cloneNode(true) as HTMLLinkElement;

                nextLink.removeAttribute("id");
                nextLink.href = `${styleUrl}?v=${Date.now()}`;

                // 신규 CSS 로딩 완료 후 기존 CSS 제거
                await new Promise<void>((resolve, reject) => {
                    nextLink.onload = () => {
                        if (isDisposed) {
                            nextLink.remove();
                            resolve();

                            return;
                        }

                        currentLink.remove();
                        nextLink.id = "shomnu-global-style";

                        previousCss = currentCss;

                        resolve();
                    };

                    nextLink.onerror = () => {
                        nextLink.remove();
                        reject(new Error("CSS 로딩 실패"));
                    };

                    currentLink.after(nextLink);
                });
            } catch (error) {
                console.warn("[SHOMNU] Style reload failed:", error);
            } finally {
                isChecking = false;
            }
        };

        // 최초 CSS 확인
        void checkStyles();

        // 500ms 간격으로 변경 감지
        const timer = window.setInterval(checkStyles, 500);

        return () => {
            isDisposed = true;
            window.clearInterval(timer);
        };
    }, []);

    return null;
}
