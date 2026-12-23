import { create } from "zustand";

export type ThemeMode = "light" | "dark";

/**
 * mode: 사용자가 고른 테마
 * dark: 실제로 화면에 적용되는 다크 모드 여부
 */
type ThemeState = {
    mode: ThemeMode;
    dark: boolean;

    setMode: (mode: ThemeMode) => void;
    toggleTheme: () => void;
};

// 테마 상태 (메모리 전용, 새로고침 시 라이트 모드)
export const useTheme = create<ThemeState>()((set) => ({
    mode: "light",
    dark: false,
    setMode: (mode) => set({ mode, dark: mode === "dark" }),

    // 헤더·로그인 화면의 전환 버튼은 현재 보이는 테마의 반대로 직접 지정한다
    toggleTheme: () => set((state) => ({ mode: state.dark ? "light" : "dark", dark: !state.dark })),
}));
