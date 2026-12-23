import { create } from "zustand";
import { createJSONStorage, persist } from "zustand/middleware";

export type AuthSession = {
    email: string;
    accessToken: string;

    // 백엔드가 판정한 관리자 여부 (메뉴 표시용, 관리자 페이지는 백엔드에서 다시 검증한다)
    isAdmin: boolean;

    // 백엔드가 판정한 라운지 입장 여부 (메뉴 표시용, 라운지 페이지는 백엔드에서 다시 검증한다)
    loungeAccess: boolean;
};

type SessionState = {
    session: AuthSession | null;

    // sessionStorage에서 세션을 다시 읽어 왔는지 (읽기 전에는 '로그인 필요'로 판단하지 않는다)
    hydrated: boolean;
    setSession: (session: AuthSession | null) => void;
};

// 인증 세션 상태: 새로고침해도 유지되도록 sessionStorage에 둔다 (탭을 닫으면 사라진다).
// 서버 렌더링 결과와 맞추기 위해 복원은 화면이 뜬 뒤 MainHeader에서 rehydrate()로 한다.
// 토큰의 유효성은 매 요청마다 백엔드가 다시 확인한다.
export const useSession = create<SessionState>()(
    persist(
        (set) => ({
            session: null,
            hydrated: false,
            setSession: (session) => set({ session }),
        }),
        {
            name: "shomnu-session",
            storage: createJSONStorage(() => sessionStorage),
            partialize: (state) => ({ session: state.session }),
            skipHydration: true,
            onRehydrateStorage: () => () => useSession.setState({ hydrated: true }),
        }
    )
);
