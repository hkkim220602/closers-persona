"use client";

import { useCallback, useEffect, useState } from "react";
import { ExternalLink, RefreshCw, Save } from "lucide-react";

// 백엔드 /persona API 응답·요청 (Pydantic PersonaModel / PersonaFeatureListResponse / PersonaHealthResponse / PersonaFeatureUpdate)
type PersonaStatus = "open" | "coming_soon" | "hidden";

type PersonaFeature = {
    readonly id: string;
    readonly slug: string;
    readonly title: string;
    readonly description: string;
    readonly thumbnail: string;
    readonly link_path: string;
    readonly status: PersonaStatus;
    readonly sort_order: number;
    readonly updated_at: string;
};

type PersonaFeatureList = {
    readonly items: readonly PersonaFeature[];
    readonly site_url: string;
};

type PersonaHealth = {
    readonly site_url: string;
    readonly healthy: boolean;
    readonly http_status: number | null;
    readonly response_ms: number | null;
    readonly checked_at: string;
};

type PersonaFeatureUpdate = {
    readonly title: string;
    readonly description: string;
    readonly status: PersonaStatus;
    readonly sort_order: number;
};

type Load<T> =
    | { readonly status: "loading" }
    | { readonly status: "failed"; readonly message: string }
    | { readonly status: "ready"; readonly data: T };

const STATUS_LABELS: Record<PersonaStatus, string> = {
    open: "공개",
    coming_soon: "준비 중",
    hidden: "숨김",
};

const timeFormat = new Intl.DateTimeFormat("ko-KR", { dateStyle: "medium", timeStyle: "short" });

async function readError(response: Response, fallback: string): Promise<string> {
    try {
        const body: unknown = await response.json();
        const detail = typeof body === "object" && body !== null ? (body as { detail?: unknown }).detail : undefined;

        if (typeof detail === "string") return detail;
    } catch {
        // 본문이 JSON이 아니면 기본 문구를 쓴다.
    }

    return response.status === 422 ? "입력값을 확인해 주세요." : fallback;
}

/**
 * 카드 1개 수정 행: 바꾼 값이 있을 때만 저장 버튼이 켜진다.
 */
function PersonaFeatureRow({
    accessToken,
    siteUrl,
    feature,
    onSaved,
}: {
    readonly accessToken: string;
    readonly siteUrl: string;
    readonly feature: PersonaFeature;
    readonly onSaved: (feature: PersonaFeature) => void;
}) {
    const [draft, setDraft] = useState<PersonaFeatureUpdate>({
        title: feature.title,
        description: feature.description,
        status: feature.status,
        sort_order: feature.sort_order,
    });
    const [saving, setSaving] = useState(false);
    const [message, setMessage] = useState<{ readonly error: boolean; readonly text: string } | null>(null);

    const dirty =
        draft.title !== feature.title ||
        draft.description !== feature.description ||
        draft.status !== feature.status ||
        draft.sort_order !== feature.sort_order;

    async function save() {
        setSaving(true);
        setMessage(null);

        try {
            const response = await fetch(`/api/persona/features/${encodeURIComponent(feature.slug)}`, {
                method: "PATCH",
                headers: { "Content-Type": "application/json", Authorization: `Bearer ${accessToken}` },
                body: JSON.stringify(draft),
            });

            if (!response.ok) {
                setMessage({ error: true, text: await readError(response, "저장하지 못했습니다.") });

                return;
            }

            const saved = (await response.json()) as PersonaFeature;

            setDraft({
                title: saved.title,
                description: saved.description,
                status: saved.status,
                sort_order: saved.sort_order,
            });

            setMessage({ error: false, text: "저장했습니다." });
            onSaved(saved);
        } catch {
            setMessage({ error: true, text: "백엔드 서버에 연결하지 못했습니다." });
        } finally {
            setSaving(false);
        }
    }

    return (
        <li className={`admin-persona-feature is-${draft.status}`}>
            {/* 썸네일은 Persona 서버가 제공한다 (외부 주소라 next/image 대상이 아니다) */}
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={`${siteUrl}${feature.thumbnail}`} alt="" loading="lazy" width={160} height={90} />

            <div className="admin-persona-fields">
                <label>
                    <span>제목</span>
                    <input
                        type="text"
                        maxLength={60}
                        value={draft.title}
                        onChange={(event) => setDraft({ ...draft, title: event.target.value })}
                    />
                </label>
                <label>
                    <span>설명</span>
                    <input
                        type="text"
                        maxLength={200}
                        value={draft.description}
                        onChange={(event) => setDraft({ ...draft, description: event.target.value })}
                    />
                </label>
                <label>
                    <span>상태</span>
                    <select
                        value={draft.status}
                        onChange={(event) => setDraft({ ...draft, status: event.target.value as PersonaStatus })}
                    >
                        {(Object.keys(STATUS_LABELS) as PersonaStatus[]).map((value) => (
                            <option key={value} value={value}>
                                {STATUS_LABELS[value]}
                            </option>
                        ))}
                    </select>
                </label>
                <label>
                    <span>순서</span>
                    <input
                        type="number"
                        min={0}
                        max={999}
                        value={draft.sort_order}
                        onChange={(event) => setDraft({ ...draft, sort_order: Number(event.target.value) })}
                    />
                </label>
            </div>

            <div className="admin-persona-actions">
                <small>
                    {feature.slug}
                    {feature.link_path && (
                        <>
                            {" · "}
                            <a href={`${siteUrl}${feature.link_path}`} target="_blank" rel="noreferrer">
                                {feature.link_path}
                            </a>
                        </>
                    )}
                </small>
                <button type="button" onClick={() => void save()} disabled={!dirty || saving || !draft.title.trim()}>
                    <Save aria-hidden="true" />
                    {saving ? "저장 중" : "저장"}
                </button>
                {message && (
                    <small className={message.error ? "is-error" : "is-ok"} role={message.error ? "alert" : "status"}>
                        {message.text}
                    </small>
                )}
            </div>
        </li>
    );
}

/**
 * 서비스 관리 > Persona: persona.shomnu.com 상태 확인, 바로가기, 홈 화면 기능 카드 관리 (FastAPI /persona 경유)
 */
export function AdminPersona({ accessToken }: { readonly accessToken: string }) {
    const [health, setHealth] = useState<Load<PersonaHealth>>({ status: "loading" });
    const [features, setFeatures] = useState<Load<PersonaFeatureList>>({ status: "loading" });
    const [reloadKey, setReloadKey] = useState(0);

    const authorized = useCallback(
        (path: string, signal: AbortSignal) =>
            fetch(path, { headers: { Authorization: `Bearer ${accessToken}` }, signal }),
        [accessToken]
    );

    useEffect(() => {
        const controller = new AbortController();

        authorized("/api/persona/status", controller.signal)
            .then(async (response) => {
                setHealth(
                    response.ok
                        ? { status: "ready", data: (await response.json()) as PersonaHealth }
                        : { status: "failed", message: await readError(response, "상태를 확인하지 못했습니다.") }
                );
            })
            .catch(() => {
                if (!controller.signal.aborted) {
                    setHealth({ status: "failed", message: "백엔드 서버에 연결하지 못했습니다." });
                }
            });

        authorized("/api/persona/features", controller.signal)
            .then(async (response) => {
                setFeatures(
                    response.ok
                        ? { status: "ready", data: (await response.json()) as PersonaFeatureList }
                        : { status: "failed", message: await readError(response, "카드 목록을 불러오지 못했습니다.") }
                );
            })
            .catch(() => {
                if (!controller.signal.aborted) {
                    setFeatures({ status: "failed", message: "백엔드 서버에 연결하지 못했습니다." });
                }
            });

        return () => controller.abort();
    }, [authorized, reloadKey]);

    function reload() {
        setHealth({ status: "loading" });
        setFeatures({ status: "loading" });
        setReloadKey((key) => key + 1);
    }

    // 저장한 카드를 목록에 반영하고 순서대로 다시 정렬한다
    function applySaved(saved: PersonaFeature) {
        setFeatures((current) =>
            current.status === "ready"
                ? {
                      status: "ready",
                      data: {
                          ...current.data,
                          items: current.data.items
                              .map((item) => (item.slug === saved.slug ? saved : item))
                              .sort((a, b) => a.sort_order - b.sort_order || a.title.localeCompare(b.title)),
                      },
                  }
                : current
        );
    }

    const siteUrl =
        features.status === "ready"
            ? features.data.site_url
            : health.status === "ready"
              ? health.data.site_url
              : "https://persona.shomnu.com";
    const counts =
        features.status === "ready"
            ? (Object.keys(STATUS_LABELS) as PersonaStatus[]).map(
                  (value) => [value, features.data.items.filter((item) => item.status === value).length] as const
              )
            : [];

    return (
        <div className="admin-persona">
            <header className="admin-section-head admin-mailbox-head">
                <div>
                    <h2>Persona 관리</h2>
                    <p>persona.shomnu.com 서비스 상태와 홈 화면 기능 카드</p>
                </div>
                <div className="admin-mailbox-actions">
                    <button type="button" onClick={reload} disabled={health.status === "loading"}>
                        <RefreshCw aria-hidden="true" />
                        새로고침
                    </button>
                    <a className="admin-persona-open" href={siteUrl} target="_blank" rel="noreferrer">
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
                    {health.status === "ready" && (
                        <strong className={health.data.healthy ? "is-up" : "is-down"}>
                            {health.data.healthy ? "정상" : "응답 없음"}
                        </strong>
                    )}
                </li>
                <li>
                    <span>응답 시간</span>
                    <strong>
                        {health.status === "ready" && health.data.response_ms !== null
                            ? `${health.data.response_ms.toLocaleString("ko-KR")} ms`
                            : "—"}
                    </strong>
                </li>
                {counts.map(([value, count]) => (
                    <li key={value}>
                        <span>{STATUS_LABELS[value]} 카드</span>
                        <strong>{count}개</strong>
                    </li>
                ))}
            </ul>
            {health.status === "ready" && (
                <small className="admin-persona-checked">
                    마지막 확인: {timeFormat.format(new Date(health.data.checked_at))}
                    {health.data.http_status !== null && ` · HTTP ${health.data.http_status}`}
                </small>
            )}

            <section className="admin-card" aria-labelledby="admin-persona-features-title">
                <h3 id="admin-persona-features-title">홈 화면 기능 카드</h3>
                <small>
                    순서가 작은 카드가 앞에 옵니다. 숨김은 홈 화면에 표시하지 않을 카드입니다. (홈 화면 연결은 다음
                    단계)
                </small>
                {features.status === "loading" && <p role="status">카드 목록을 불러오는 중입니다.</p>}
                {features.status === "failed" && (
                    <p className="admin-email-result is-error" role="alert">
                        {features.message}
                    </p>
                )}
                {features.status === "ready" && (
                    <ul className="admin-persona-features">
                        {features.data.items.map((feature) => (
                            <PersonaFeatureRow
                                key={feature.slug}
                                accessToken={accessToken}
                                siteUrl={features.data.site_url}
                                feature={feature}
                                onSaved={applySaved}
                            />
                        ))}
                    </ul>
                )}
            </section>
        </div>
    );
}
