"use client";

/** The browser's "install this app" offer (Chrome on Android). It fires once, early, so it is captured here and
 * kept until the player presses Install on Profile. */
interface InstallEvent extends Event {
  prompt: () => Promise<void>;
  userChoice: Promise<{ outcome: "accepted" | "dismissed" }>;
}

let deferred: InstallEvent | null = null;
const listeners = new Set<() => void>();
const notify = () => listeners.forEach((l) => l());

export function captureInstallOffer() {
  window.addEventListener("beforeinstallprompt", (e) => { e.preventDefault(); deferred = e as InstallEvent; notify(); });
  window.addEventListener("appinstalled", () => { deferred = null; notify(); });
}

export const subscribeInstall = (l: () => void) => { listeners.add(l); return () => { listeners.delete(l); }; };
export const canInstall = () => deferred !== null;
export const isInstalled = () => typeof window !== "undefined" && window.matchMedia("(display-mode: standalone)").matches;

export async function install(): Promise<void> {
  const e = deferred;
  if (!e) return;
  deferred = null;
  notify();
  await e.prompt();
  await e.userChoice;
}
