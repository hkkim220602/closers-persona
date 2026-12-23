import type { Metadata } from "next";

import { PersonaDevShell } from "@/app/(dev)/PersonaDevShell";

export const metadata: Metadata = {
    title: "Persona 관리 (dev) | SHOMNU",
    robots: { index: false, follow: false },
};

/**
 * Persona 단독 개발용 첫 화면 (shomnu-ai로 merge 하지 않는다)
 */
export default function PersonaDevPage() {
    return <PersonaDevShell />;
}
