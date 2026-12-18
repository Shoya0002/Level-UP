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
  const bootstrap = useGame((s) => s.bootstrap);
  const router = useRouter();
  const path = usePathname();

  useEffect(() => {
    if (booted) return;
    if (process.env.NODE_ENV !== "production" && new URLSearchParams(window.location.search).has("noboot")) {
      setBooted();
      void bootstrap();
      return;
    }
    router.replace(`/?next=${encodeURIComponent(path)}`);
  }, [booted, path, router, setBooted, bootstrap]);

  return booted ? <>{children}</> : null;
}

/** Players who have not finished onboarding go to Welcome; finished players cannot re-enter it. */
export function OnboardingGuard({ children, need }: { children: React.ReactNode; need: "onboarded" | "not-onboarded" }) {
  const onboarded = useGame((s) => s.game.onboarded);
  const auth = useGame((s) => s.auth);
  const loaded = useGame((s) => s.loaded);
  const router = useRouter();
  const ok = need === "onboarded" ? onboarded : !onboarded;
  useEffect(() => {
    if (auth === "signedOut") router.replace("/login");
    else if (loaded && !ok) router.replace(need === "onboarded" ? "/welcome" : "/home");
  }, [ok, need, router, auth, loaded]);
  // Nothing shows until the player's data is in (the API build) and the sign-in is valid.
  return loaded && auth !== "signedOut" && ok ? <>{children}</> : null;
}
