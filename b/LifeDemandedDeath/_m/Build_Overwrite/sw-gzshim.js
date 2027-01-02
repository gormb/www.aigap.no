// UE_SW_GZ_SHIM: prepended to the staged sw.js by finalize_wasm.ps1.
// The staged module is published as its gzip sibling (<name>.wasm.gz): GitHub Pages sends no Content-Encoding and
// rejects files over 100 MB. The page translates its own .wasm fetches in wasm-gzshim.js; this worker's fills and
// range fallbacks fetch listed URLs directly, so they need the same translation. A .wasm request is answered from
// .wasm.gz (decompressed) when that sibling exists; otherwise the original request runs unchanged.
const __ueFetch = typeof self.fetch === 'function' ? self.fetch.bind(self) : null;
if (__ueFetch && typeof DecompressionStream === 'function') {
  self.fetch = function (input, init) {
    const req = typeof Request !== 'undefined' && input instanceof Request ? input : null;
    const raw = req ? req.url : String(input);
    let u; try { u = new URL(raw, self.location.href); } catch (e) { return __ueFetch(input, init); }
    if (!/\.wasm$/i.test(u.pathname)) return __ueFetch(input, init);
    const cacheMode = (req && req.cache) || (init && init.cache);
    if (cacheMode === 'only-if-cached') return __ueFetch(input, init); // probes the listed URL in the HTTP cache
    const headers = new Headers(req ? req.headers : (init && init.headers) || undefined);
    const rangeHeader = headers.get('Range');
    headers.delete('Range');
    const gz = new URL(u.href); gz.pathname += '.gz';
    const opts = req
      ? { method: req.method, headers, signal: req.signal, cache: req.cache, mode: req.mode === 'navigate' ? 'same-origin' : req.mode, credentials: req.credentials, redirect: req.redirect, integrity: req.integrity }
      : Object.assign({}, init || {}, { headers });
    if (opts.mode === 'navigate') opts.mode = 'same-origin';
    return __ueFetch(gz.href, opts).then((res) => {
      if (!res.ok || !res.body) return __ueFetch(input, init);
      const decoded = !!(res.headers.get('Content-Encoding') || /wasm/i.test(res.headers.get('Content-Type') || ''));
      if (rangeHeader) {
        return new Response(decoded ? res.body : res.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer().then((all) => {
          const m = /^bytes=(\d*)-(\d*)$/i.exec(String(rangeHeader).trim()) || [];
          let a = m[1] ? Number(m[1]) : m[2] ? all.byteLength - Number(m[2]) : 0;
          let b = m[1] && m[2] ? Number(m[2]) : all.byteLength - 1;
          a = Math.max(0, Math.min(all.byteLength, a));
          b = Math.max(a - 1, Math.min(all.byteLength - 1, b));
          const chunk = all.slice(a, b + 1);
          return new Response(chunk, { status: 206, statusText: 'Partial Content', headers: {
            'Content-Type': 'application/wasm', 'Content-Range': `bytes ${a}-${b}/${all.byteLength}`, 'Content-Length': String(chunk.byteLength) } });
        });
      }
      const body = decoded ? res.body : res.body.pipeThrough(new DecompressionStream('gzip'));
      return new Response(body, { status: 200, headers: { 'Content-Type': 'application/wasm' } });
    }).catch(() => __ueFetch(input, init));
  };
}
