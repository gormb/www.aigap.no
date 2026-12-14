addEventListener('install', () => skipWaiting());
addEventListener('activate', e => e.waitUntil(clients.claim()));
addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (!u.pathname.endsWith('.wasm')) return;
  e.respondWith(fetch(u + '.br').then(r =>
    r.ok ? new Response(r.body.pipeThrough(new DecompressionStream('br')),
                       { headers: { 'Content-Type': 'application/wasm' } })
         : fetch(e.request)));
});