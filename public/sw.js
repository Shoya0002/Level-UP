// Level Up service worker: shows push notifications. It caches nothing.
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));

self.addEventListener("push", (event) => {
  let d = {};
  try { d = event.data ? event.data.json() : {}; } catch { /* not JSON */ }
  event.waitUntil(
    self.registration.showNotification(d.title || "Level Up", {
      body: d.body || "",
      tag: d.tag || "levelup",
      icon: "/icon-192.png",
      badge: "/icon-192.png",
      data: { url: d.url || "/home" },
    }),
  );
});

self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  const url = (event.notification.data && event.notification.data.url) || "/home";
  event.waitUntil(
    self.clients.matchAll({ type: "window", includeUncontrolled: true }).then((list) => {
      for (const c of list) { if ("focus" in c) return c.focus(); }
      return self.clients.openWindow(url);
    }),
  );
});
