"use client";

import { useEffect, useState, type FormEvent, type ReactNode } from "react";
import { LogIn, LogOut, ShieldCheck, ShieldX } from "lucide-react";

import { AdminPersona } from "@/app/(site)/admin/AdminPersona";
import { SiteTheme } from "@/components/layout/site-theme";
import { useSession } from "@/stores/session-store";

type AdminCheck = {
    readonly token: string;
    readonly allowed: boolean;
    readonly message: string;
};

/**
 * Persona 단독 개발 셸 (shomnu-ai로 merge 하지 않는다)
 * - shomnu-ai의 로그인(/api/login) → 관리자 확인(/api/auth/session) 흐름을 그대로 따른다.
 * - 확인이 끝나면 shomnu-ai 관리자 콘솔과 같은 AdminPersona 화면을 보여 준다.
 */
export function PersonaDevShell() {
    const session = useSession((state) => state.session);
    const hydrated = useSession((state) => state.hydrated);
    const setSession = useSession((state) => state.setSession);
    const accessToken = session?.accessToken ?? "";
    const [check, setCheck] = useState<AdminCheck | null>(null);

    useEffect(() => {
        void useSession.persist.rehydrate();
    }, []);

    useEffect(() => {
        if (!accessToken) return;

        const controller = new AbortController();

        // 관리자 권한은 백엔드가 토큰을 재검증해 확정한다 (Fail-Closed)
        fetch("/api/auth/session", {
            headers: { Authorization: `Bearer ${accessToken}` },
            signal: controller.signal,
        })
            .then(async (response) => {
                const data = (await response.json().catch(() => null)) as {
                    is_admin?: boolean;
                    detail?: string;
                } | null;

                setCheck({
                    token: accessToken,
                    allowed: response.ok && data?.is_admin === true,
                    message: response.ok ? "" : data?.detail || "관리자 권한을 확인할 수 없습니다.",
                });
            })
            .catch(() => {
                if (controller.signal.aborted) return;

                setCheck({ token: accessToken, allowed: false, message: "인증 서버에 연결할 수 없습니다." });
            });

        return () => controller.abort();
    }, [accessToken]);

    function logout() {
        setSession(null);
        setCheck(null);
    }

    let body;

    if (!hydrated) {
        body = <State icon={<ShieldCheck aria-hidden="true" />} title="로그인 정보 확인 중" busy />;
    } else if (!session) {
        body = <DevLogin />;
    } else if (check?.token !== accessToken) {
        body = <State icon={<ShieldCheck aria-hidden="true" />} title="관리자 권한 확인 중" busy />;
    } else if (!check.allowed) {
        body = (
            <State icon={<ShieldX aria-hidden="true" />} title="접근 권한이 없습니다" message={check.message}>
                <button type="button" onClick={logout}>
                    다른 계정으로 로그인
                </button>
            </State>
        );
    } else {
        body = (
            <div className="mx-auto grid max-w-6xl gap-4 p-6">
                <div className="flex items-center justify-between text-sm">
                    <span>
                        <strong>Persona dev</strong> · {session.email}
                    </span>
                    <button type="button" className="inline-flex items-center gap-1" onClick={logout}>
                        <LogOut aria-hidden="true" className="size-4" />
                        로그아웃
                    </button>
                </div>
                <AdminPersona accessToken={accessToken} />
            </div>
        );
    }

    return <SiteTheme>{body}</SiteTheme>;
}

function State({
    icon,
    title,
    message = "잠시만 기다려 주세요.",
    busy = false,
    children,
}: {
    readonly icon: ReactNode;
    readonly title: string;
    readonly message?: string;
    readonly busy?: boolean;
    readonly children?: ReactNode;
}) {
    return (
        <section className="admin-main" aria-busy={busy || undefined}>
            <div className="admin-main-state" role={busy ? "status" : "alert"}>
                {icon}
                <h1>{title}</h1>
                <p>{message}</p>
                {children}
            </div>
        </section>
    );
}

function DevLogin() {
    const setSession = useSession((state) => state.setSession);
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [error, setError] = useState("");
    const [pending, setPending] = useState(false);

    async function handleSubmit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();

        if (pending) return;

        setError("");
        setPending(true);

        try {
            const response = await fetch("/api/login", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email: email.trim(), password }),
            });
            const data = (await response.json().catch(() => null)) as {
                email?: string;
                access_token?: string;
                is_admin?: boolean;
                lounge_access?: boolean;
                detail?: string;
            } | null;

            if (!response.ok) throw new Error(data?.detail || "로그인에 실패했습니다.");

            if (!data?.email || !data.access_token) {
                throw new Error("Supabase 로그인 승인 정보를 확인할 수 없습니다.");
            }

            setSession({
                email: data.email,
                accessToken: data.access_token,
                isAdmin: data.is_admin === true,
                loungeAccess: data.lounge_access === true,
            });
        } catch (err) {
            setError(
                err instanceof TypeError
                    ? "인증 서버에 연결할 수 없습니다."
                    : err instanceof Error
                      ? err.message
                      : "로그인에 실패했습니다."
            );
        } finally {
            setPending(false);
        }
    }

    return (
        <section className="admin-main">
            <form className="admin-card mx-auto w-full max-w-sm" onSubmit={handleSubmit} noValidate>
                <h3 className="flex items-center gap-2">
                    <LogIn aria-hidden="true" className="size-4" />
                    Persona 관리자 로그인 (dev)
                </h3>
                <label className="grid gap-1 text-sm">
                    <span>이메일</span>
                    <input
                        className="rounded border px-2 py-1"
                        type="email"
                        autoComplete="username"
                        value={email}
                        onChange={(event) => setEmail(event.target.value)}
                    />
                </label>
                <label className="grid gap-1 text-sm">
                    <span>비밀번호</span>
                    <input
                        className="rounded border px-2 py-1"
                        type="password"
                        autoComplete="current-password"
                        value={password}
                        onChange={(event) => setPassword(event.target.value)}
                    />
                </label>
                {error && (
                    <small className="text-red-600" role="alert">
                        {error}
                    </small>
                )}
                <button type="submit" className="rounded border px-3 py-1.5" disabled={pending}>
                    {pending ? "확인 중" : "로그인"}
                </button>
            </form>
        </section>
    );
}
