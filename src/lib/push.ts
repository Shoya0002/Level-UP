"use client";

import { send } from "@/lib/data/api";

/** Web Push on this device. Only used with the server (the mock has nothing to push). */
export type PushStatus = "unsupported" | "unavailable" | "denied" | "off" | "on";

const FLAG = "lu-push";

/** True when this device has a push subscription (the tab then skips its own in-page notifications). */
export const pushOn = () => typeof localStorage !== "undefined" && localStorage.getItem(FLAG) === "1";

export const pushSupported = () =>
  typeof window !== "undefined" && "serviceWorker" in navigator && "PushManager" in window && "Notification" in window;

/** Registers the service worker (once). Safe to call again. */
export async function registerWorker(): Promise<ServiceWorkerRegistration | null> {
  if (!pushSupported()) return null;
  try {
    return await navigator.serviceWorker.register("/sw.js", { scope: "/", updateViaCache: "none" });
  } catch {
    return null;
  }
}

function keyBytes(b64url: string): Uint8Array<ArrayBuffer> {
  const pad = "=".repeat((4 - (b64url.length % 4)) % 4);
  const raw = atob((b64url + pad).replace(/-/g, "+").replace(/_/g, "/"));
  const out = new Uint8Array(new ArrayBuffer(raw.length));
  for (let i = 0; i < raw.length; i++) out[i] = raw.charCodeAt(i);
  return out;
}

async function current(): Promise<PushSubscription | null> {
  if (!pushSupported()) return null;
  const reg = (await navigator.serviceWorker.getRegistration("/")) ?? (await registerWorker());
  return reg ? reg.pushManager.getSubscription() : null;
}

export async function pushStatus(): Promise<PushStatus> {
  if (!pushSupported()) return "unsupported";
  if (Notification.permission === "denied") return "denied";
  const sub = await current();
  if (typeof localStorage !== "undefined") {
    if (sub) localStorage.setItem(FLAG, "1");
    else localStorage.removeItem(FLAG);
  }
  return sub ? "on" : "off";
}

/** Ask permission, subscribe this device and tell the server. Resolves with an error message, or null. */
export async function enablePush(): Promise<string | null> {
  if (!pushSupported()) return "This browser does not support push notifications.";
  const k = await send("GET", "/push/key");
  if (k.offline) return "SYSTEM OFFLINE. Try again when you are back online.";
  const key = (k.body as { key?: string } | null)?.key;
  if (k.status !== 200 || !key) return "Push notifications are not set up on this server yet.";
  const perm = await Notification.requestPermission();
  if (perm !== "granted") return perm === "denied" ? "Blocked in your browser. Allow notifications for this site, then try again." : "Permission was not given.";
  const reg = await registerWorker();
  if (!reg) return "Could not start the background worker in this browser.";
  await navigator.serviceWorker.ready;
  let sub: PushSubscription;
  try {
    sub = (await reg.pushManager.getSubscription()) ?? (await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: keyBytes(key) }));
  } catch {
    return "Could not turn on push notifications in this browser.";
  }
  const json = sub.toJSON() as { endpoint?: string; keys?: { p256dh?: string; auth?: string } };
  const r = await send("POST", "/push/subscribe", { endpoint: json.endpoint, keys: { p256dh: json.keys?.p256dh, auth: json.keys?.auth } });
  if (r.offline) return "SYSTEM OFFLINE. Try again when you are back online.";
  if (r.status !== 201) return "The server did not accept the subscription. Try again.";
  localStorage.setItem(FLAG, "1");
  return null;
}

export async function disablePush(): Promise<string | null> {
  const sub = await current();
  if (sub) {
    const endpoint = sub.endpoint;
    await sub.unsubscribe().catch(() => false);
    const r = await send("DELETE", "/push/subscribe", { endpoint });
    if (r.offline) return "SYSTEM OFFLINE. The server will drop this device on its own once it is unreachable.";
  }
  localStorage.removeItem(FLAG);
  return null;
}
