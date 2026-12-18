import { useGame } from "@/store/game";

type Router = { replace: (href: string) => void };

/** Wait until the game state has been loaded (it is retried in the background while the server is unreachable). */
function untilLoaded(): Promise<void> {
  return new Promise((resolve) => {
    const done = (s: ReturnType<typeof useGame.getState>) => s.loaded || s.auth === "signedOut";
    if (done(useGame.getState())) return resolve();
    const unsub = useGame.subscribe((s) => { if (done(s)) { unsub(); resolve(); } });
  });
}

/**
 * Sign-in is settled: load the player and go where they belong. Signed out: Sign in. A new account: Welcome.
 * Everyone else: `next` (when it is a path inside the app) or Home.
 */
export async function enterGame(router: Router, next?: string | null, onWaiting?: () => void): Promise<void> {
  const store = useGame.getState();
  const result = await store.bootstrap();
  if (result === "offline") {
    onWaiting?.();
    await untilLoaded();
  }
  const s = useGame.getState();
  if (result === "signedOut" || s.auth === "signedOut") return router.replace("/login");
  router.replace(s.game.onboarded ? (next ?? "/home") : "/welcome");
}
