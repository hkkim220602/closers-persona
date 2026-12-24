"use client";

import { useEffect, useState } from "react";
import { ExternalLink, RefreshCw } from "lucide-react";

type Health =
    | { readonly status: "loading" }
    | { readonly status: "failed"; readonly message: string }
    | { readonly status: "ready"; readonly responseMs: number; readonly checkedAt: string };

const timeFormat = new Intl.DateTimeFormat("ko-KR", { dateStyle: "medium", timeStyle: "short" });

/**
 * Persona 관리 화면: 현재 FastAPI 상태를 확인한다.
 * 기존 통합 카드 관리 API는 폐기되었으며 기능별 API가 구현될 때까지 편집은 제공하지 않는다.
 */
export function PersonaHealthPanel({ accessToken }: { readonly accessToken: string }) {
    const [health, setHealth] = useState<Health>({ status: "loading" });
    const [reloadKey, setReloadKey] = useState(0);

    useEffect(() => {
        const controller = new AbortController();
        const started = performance.now();

        fetch("/api/health", {
            headers: { Authorization: `Bearer ${accessToken}` },
            signal: controller.signal,
            cache: "no-store",
        })
            .then(async (response) => {
                const data: unknown = await response.json().catch(() => null);
                const healthy =
                    response.ok &&
                    typeof data === "object" &&
                    data !== null &&
                    "status" in data &&
                    data.status === "healthy";

                if (controller.signal.aborted) return;

                setHealth(
                    healthy
                        ? {
                              status: "ready",
                              responseMs: Math.round(performance.now() - started),
                              checkedAt: new Date().toISOString(),
                          }
                        : { status: "failed", message: "서버 상태를 확인하지 못했습니다." }
                );
            })
            .catch(() => {
                if (!controller.signal.aborted) {
                    setHealth({ status: "failed", message: "백엔드 서버에 연결하지 못했습니다." });
                }
            });

        return () => controller.abort();
    }, [accessToken, reloadKey]);

    function reload() {
        setHealth({ status: "loading" });
        setReloadKey((key) => key + 1);
    }

    return (
        <div className="admin-persona">
            <header className="admin-section-head admin-mailbox-head">
                <div>
                    <h2>Persona 관리</h2>
                    <p>서비스 상태와 홈 화면 기능 카드</p>
                </div>
                <div className="admin-mailbox-actions">
                    <button type="button" onClick={reload} disabled={health.status === "loading"}>
                        <RefreshCw aria-hidden="true" />
                        새로고침
                    </button>
                    <a className="admin-persona-open" href="/" target="_blank" rel="noreferrer">
                        <ExternalLink aria-hidden="true" />
                        사이트 열기
                    </a>
                </div>
            </header>

            <ul className="admin-dashboard-stats admin-persona-summary">
                <li>
                    <span>서버 상태</span>
                    {health.status === "loading" && <strong className="is-muted">확인 중</strong>}
                    {health.status === "failed" && <strong className="is-down">{health.message}</strong>}
                    {health.status === "ready" && <strong className="is-up">정상</strong>}
                </li>
                <li>
                    <span>응답 시간</span>
                    <strong>{health.status === "ready" ? `${health.responseMs.toLocaleString("ko-KR")} ms` : "—"}</strong>
                </li>
            </ul>
            {health.status === "ready" && (
                <small className="admin-persona-checked">
                    마지막 확인: {timeFormat.format(new Date(health.checkedAt))}
                </small>
            )}

            <section className="admin-card" aria-labelledby="admin-persona-features-title">
                <h3 id="admin-persona-features-title">홈 화면 기능 카드</h3>
                <p role="status">기능별 API 연결 준비 중입니다. 카드 조회 및 편집은 아직 제공되지 않습니다.</p>
            </section>
        </div>
    );
}
