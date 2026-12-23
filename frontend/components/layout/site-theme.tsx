"use client";

import type { ReactNode } from "react";
import { useTheme } from "@/stores/theme-store";

// 다크 모드 상태를 사이트 최상위 요소에 반영
export function SiteTheme({ children }: { children: ReactNode }) {
    const dark = useTheme((state) => state.dark);

    return (
        <div className="wrap" id="home" data-theme={dark ? "dark" : "light"}>
            {children}
        </div>
    );
}
