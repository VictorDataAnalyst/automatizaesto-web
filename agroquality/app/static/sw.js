/* =====================================================================
   Ae Quality — Service Worker (offline-first del shell de la app).
   Estrategia conservadora para no servir datos viejos:
     - /api/*            -> siempre red (nunca cache). Los datos frescos
                            o la cola offline (IndexedDB) los maneja la app.
     - navegación/shell  -> red primero; si no hay señal, cae al cache.
     - estáticos propios -> stale-while-revalidate.
   ===================================================================== */
const CACHE = "aeq-shell-v1";
const SHELL = ["/", "/index.html"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  const req = e.request;
  const url = new URL(req.url);
  if (req.method !== "GET") return;                 // POST de inspecciones: lo gestiona la app
  if (url.pathname.startsWith("/api/")) return;     // datos: nunca desde cache

  // Navegación (abrir la app): red primero, cache si no hay señal.
  if (req.mode === "navigate") {
    e.respondWith(
      fetch(req).then((r) => {
        caches.open(CACHE).then((c) => c.put("/", r.clone())).catch(() => {});
        return r;
      }).catch(() => caches.match("/").then((r) => r || caches.match("/index.html")))
    );
    return;
  }

  // Estáticos del mismo origen: stale-while-revalidate.
  if (url.origin === self.location.origin) {
    e.respondWith(
      caches.match(req).then((cached) => {
        const net = fetch(req).then((r) => {
          if (r && r.status === 200) caches.open(CACHE).then((c) => c.put(req, r.clone())).catch(() => {});
          return r;
        }).catch(() => cached);
        return cached || net;
      })
    );
  }
});
