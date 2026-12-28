// Cross-origin isolation under /b/ (GitHub Pages cannot send COOP/COEP).
// Applied to reader navigations and to the Wasm experience page when it is framed by the reader.
const SCOPE = new URL(self.registration.scope);
const READER = new URL('_r/', SCOPE).pathname;
const WASM = new URL('LifeDemandedDeath/Wasm/', SCOPE).pathname;
const UA = (self.navigator && self.navigator.userAgent) || '';
const NO_CRED = /iPhone|iPad|iPod|Firefox|FxiOS/.test(UA) || (/Safari/i.test(UA) && !/Chrome|Chromium|CriOS|Edg|OPR|Android/i.test(UA)); // Safari/iOS (and Firefox) lack iframe credentialless

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));

self.addEventListener('fetch', e => {
    if (NO_CRED) return; // keep the reader un-isolated where COEP credentialless is unsupported
    const req = e.request;
    if (req.mode !== 'navigate') return;
    const url = new URL(req.url);
    if (url.origin !== SCOPE.origin) return;
    if (url.pathname === READER.slice(0, -1)) { // /b/_r without the trailing slash: fetch(navigate) returns an opaque redirect
        url.pathname = READER;
        e.respondWith(Response.redirect(url.href, 301));
        return;
    }
    const inReader = url.pathname.startsWith(READER);
    const inWasm = url.pathname.startsWith(WASM) && /\.html$/i.test(url.pathname);
    if (!inReader && !inWasm) return;
    e.respondWith((async () => {
        const r = await fetch(req, { redirect: 'follow' });
        if (r.redirected && r.url !== req.url) return Response.redirect(r.url, 301);
        if (r.type === 'opaqueredirect' || r.status === 0) return r;
        const h = new Headers(r.headers);
        h.set('Cross-Origin-Opener-Policy', 'same-origin');
        h.set('Cross-Origin-Embedder-Policy', 'credentialless');
        h.set('Cross-Origin-Resource-Policy', 'same-origin');
        return new Response(r.body, { status: r.status, statusText: r.statusText, headers: h });
    })());
});
