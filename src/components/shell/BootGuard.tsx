"use client";

import { useEffect } from "react";
import { usePathname, useRouter } from "next/navigation";
import { useGame } from "@/store/game";

/**
 * Boot plays on every full page load. Until it has, any screen redirects to the boot gate ("/"),
 * which sends the player back to where they were going.
 * Dev only: add ?noboot=1 to the first URL to skip it (tests and quick checks). Not available in production.
 */
export function BootGuard({ children }: { children: React.ReactNode }) {
  const booted = useGame((s) => s.booted);
  const setBooted = useGame((s) => s.setBooted);
  const router = useRouter();
  const path = usePathname();

  useEffect(() => {
    if (booted) return;
    if (process.env.NODE_ENV !== "production" && new URLSearchParams(window.location.search).has("noboot")) {
      setBooted();
      return;
    }
    router.replace(`/?next=${encodeURIComponent(path)}`);
  }, [booted, path, router, setBooted]);

  return booted ? <>{children}</> : null;
}

/** Players who have not finished onboarding go to Welcome; finished players cannot re-enter it. */
export function OnboardingGuard({ children, need }: { children: React.ReactNode; need: "onboarded" | "not-onboarded" }) {
  const onboarded = useGame((s) => s.game.onboarded);
  const router = useRouter();
  const ok = need === "onboarded" ? onboarded : !onboarded;
  useEffect(() => {
    if (!ok) router.replace(need === "onboarded" ? "/welcome" : "/home");
  }, [ok, need, router]);
  return ok ? <>{children}</> : null;
}
