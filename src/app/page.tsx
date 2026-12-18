"use client";

import { Suspense, useCallback, useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { BootScreen } from "@/components/shell/BootScreen";
import { enterGame } from "@/lib/enter";
import { SCENARIOS } from "@/mocks/scenarios";
import { useGame } from "@/store/game";

/** Only same-site paths are allowed as a return target. */
const safeNext = (n: string | null) => (n && n.startsWith("/") && !n.startsWith("//") && n !== "/" ? n : null);

function Gate() {
  const router = useRouter();
  const params = useSearchParams();
  const next = safeNext(params.get("next"));
  const setBooted = useGame((s) => s.setBooted);

  // Dev only: /?scenario=newPlayer starts a preview state (same states as the preview strip).
  const devScenario = process.env.NODE_ENV !== "production" ? params.get("scenario") : null;
  const scenarioId = SCENARIOS.find((s) => s.id === devScenario)?.id;
  const setScenario = useGame((s) => s.setScenario);
  useEffect(() => {
    if (scenarioId) void setScenario(scenarioId);
  }, [scenarioId, setScenario]);

  // The player's data loads while the boot sequence plays (the API build); the boot waits for it if it is slow.
  const bootstrap = useGame((s) => s.bootstrap);
  useEffect(() => { void bootstrap(); }, [bootstrap]);

  const [syncing, setSyncing] = useState(false);
  const done = useCallback(() => {
    setBooted();
    void enterGame(router, next, () => setSyncing(true));
  }, [next, router, setBooted]);

  return (
    <>
      <BootScreen onDone={done} />
      {syncing && <div className="boot-sync" role="status">SYNCING… THE SERVER IS WAKING UP.</div>}
    </>
  );
}

export default function Root() {
  return (
    <Suspense fallback={null}>
      <Gate />
    </Suspense>
  );
}
