// Serves the game's WebAssembly module from its gzip sibling.
// GitHub Pages cannot send Content-Encoding and the raw module is larger than the
// site's per-file limit, so the page decompresses it here instead.
// The service worker (sw.js) carries the same translation for its own fetches.
(() => {
  "use strict";
  const isWasm = /\.wasm$/i;
  const original = window.fetch ? window.fetch.bind(window) : null;
  if (!original || typeof DecompressionStream !== "function") return;

  window.fetch = function (input, init) {
    const request = typeof Request !== "undefined" && input instanceof Request ? input : null;
    const url = request ? request.url : (typeof input === "string" ? input : (input && input.url) || "");
    let parsed;
    try { parsed = new URL(url, location.href); } catch (e) { return original(input, init); }
    if (!isWasm.test(parsed.pathname)) return original(input, init);
    // the HTTP-cache probes (only-if-cached) ask for the listed URL itself (sw.js's HTTP copy of the module)
    const cache = (request && request.cache) || (init && init.cache);
    if (cache === "only-if-cached") return original(input, init);

    const gz = new URL(parsed.href); gz.pathname += ".gz";
    const target = request ? new Request(gz.href, request) : gz.href;
    return original(target, request ? undefined : init).then((response) => {
      if (!response.ok || !response.body) return original(input, init);
      const decoded = !!(response.headers.get("Content-Encoding") || /wasm/i.test(response.headers.get("Content-Type") || ""));
      const body = decoded ? response.body : response.body.pipeThrough(new DecompressionStream("gzip"));
      return new Response(body, { status: 200, headers: { "Content-Type": "application/wasm" } });
    }, () => original(input, init));
  };
})();