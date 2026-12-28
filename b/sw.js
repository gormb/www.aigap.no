// Cross-origin isolation under /b/ (GitHub Pages cannot send COOP/COEP).
// Applied to reader navigations and to the Wasm experience page when it is framed by the reader.
const SCOPE = new URL(self.registration.scope);
const READER = new URL('_r/', SCOPE).pathname;
const WASM = new URL('LifeDemandedDeath/Wasm/', SCOPE).pathname;

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));

self.addEventListener('fetch', e => {
    const req = e.request;
    if (req.mode !== 'navigate') return;
    const url = new URL(req.url);
    if (url.origin !== SCOPE.origin) return;
    const inReader = url.pathname === READER.slice(0, -1) || url.pathname.startsWith(READER);
    const inWasm = url.pathname.startsWith(WASM) && /\.html$/i.test(url.pathname);
    if (!inReader && !inWasm) return;
    e.respondWith((async () => {
        const r = await fetch(req);
        const h = new Headers(r.headers);
        h.set('Cross-Origin-Opener-Policy', 'same-origin');
        h.set('Cross-Origin-Embedder-Policy', 'credentialless');
        h.set('Cross-Origin-Resource-Policy', 'same-origin');
        return new Response(r.body, { status: r.status, statusText: r.statusText, headers: h });
    })());
});
