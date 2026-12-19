/* ldd-bridge.js — postMessage bridge + helpers shared by the LDD iframe prototypes.
 *
 * Every message is a flat object: { ldd: 1, type: "<name>", ...payload }
 * All messages also carry a string "id" on pings to match replies.
 *
 * parent -> frame (p2f): hello, activate, pause, resume, mute, volume, music, page, theme, command, ping
 * frame -> parent (f2p): ready, progress, started, state, beat, ended, goto, log, pong
 *
 * The real UE 5.9 page has no bridge yet. Prototypes therefore run in one of two engines:
 *   "ue"   = ../Wasm/index.html (opaque page; parent talks by postMessage once a bridge exists,
 *            or by synthesized DOM events through poke() while the frame is same-origin)
 *   "demo" = demo-frame.html (transparent canvas stage that implements the full protocol)
 * engine() picks "ue" when ../Wasm/index.html is actually published, otherwise "demo".
 */
(function (global) {
  'use strict';
  var LDD = 1, VERSION = 1;
  var PASS = ['tier', 'threads', 'debug', 'compat', 'sw', 'gpucheck', 'startgate', 'harness'];

  function isLdd(d) { return !!d && typeof d === 'object' && d.ldd === LDD && typeof d.type === 'string'; }

  /* ---------------- deterministic pseudo-QR tile (illustrative, not a scannable code) ---------------- */
  function hashStr(s) {
    var h = 2166136261 >>> 0;
    for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
    return function () { h += 0x6D2B79F5; var t = h; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  }
  /* n x n boolean matrix: three finder patterns, timing rows, seeded data cells */
  function qrMatrix(text, n) {
    n = n || 25;
    var rnd = hashStr(String(text == null ? '' : text)), m = [], y, x;
    for (y = 0; y < n; y++) { m.push(new Array(n).fill(false)); }
    function finder(ox, oy) {
      for (var yy = -1; yy <= 7; yy++) for (var xx = -1; xx <= 7; xx++) {
        var X = ox + xx, Y = oy + yy; if (X < 0 || Y < 0 || X >= n || Y >= n) continue;
        var ring = Math.max(Math.abs(xx - 3), Math.abs(yy - 3));
        m[Y][X] = ring <= 1 || ring === 3;
      }
    }
    for (y = 0; y < n; y++) for (x = 0; x < n; x++) {
      var inFinder = (x < 8 && y < 8) || (x >= n - 8 && y < 8) || (x < 8 && y >= n - 8);
      if (!inFinder) m[y][x] = rnd() > 0.52;
    }
    finder(0, 0); finder(n - 7, 0); finder(0, n - 7);
    for (var i = 8; i < n - 8; i++) { m[6][i] = i % 2 === 0; m[i][6] = i % 2 === 0; }
    return m;
  }
  /* Draws the tile centred in (cx,cy) with side `size` on a 2D context. alpha multiplies everything. */
  function drawQrTile(ctx, text, cx, cy, size, opt) {
    opt = opt || {};
    var m = qrMatrix(text, opt.n || 25), n = m.length, cell = size / n, x0 = cx - size / 2, y0 = cy - size / 2, y, x;
    ctx.save();
    ctx.globalAlpha = (opt.alpha == null ? 1 : opt.alpha) * ctx.globalAlpha;
    ctx.fillStyle = opt.paper || '#f7f3ea';
    if (opt.round !== false) {
      var r = size * 0.07;
      ctx.beginPath();
      ctx.moveTo(x0 + r, y0); ctx.arcTo(x0 + size, y0, x0 + size, y0 + size, r); ctx.arcTo(x0 + size, y0 + size, x0, y0 + size, r);
      ctx.arcTo(x0, y0 + size, x0, y0, r); ctx.arcTo(x0, y0, x0 + size, y0, r); ctx.closePath(); ctx.fill();
    } else ctx.fillRect(x0, y0, size, size);
    ctx.fillStyle = opt.ink || '#14110d';
    for (y = 0; y < n; y++) for (x = 0; x < n; x++) if (m[y][x]) ctx.fillRect(x0 + x * cell, y0 + y * cell, Math.ceil(cell), Math.ceil(cell));
    ctx.restore();
  }

  /* ---------------- parent side (the HTML page that hosts the iframe) ---------------- */
  function parent(opts) {
    var frame = opts.frame, win = opts.win || global, log = opts.onLog || function () {};
    var handlers = Object.create(null), pending = {}, seq = 0;

    function on(evt, fn) { (handlers[evt] = handlers[evt] || []).push(fn); return api; }
    function emit(evt, d) {
      (handlers[evt] || []).forEach(function (fn) { try { fn(d); } catch (e) { console.error(e); } });
      if (evt !== '*') (handlers['*'] || []).forEach(function (fn) { try { fn(d); } catch (e) { console.error(e); } });
    }
    function onMessage(e) {
      var d = e.data;
      if (!isLdd(d)) return;
      if (frame && frame.contentWindow && e.source !== frame.contentWindow) return;
      if (d.type === 'pong' && d.re != null) {
        var p = pending[d.re]; if (p) { delete pending[d.re]; clearTimeout(p.timer); p.resolve(Math.max(0, Date.now() - d.t)); }
      }
      log('f2p', d); emit(d.type, d);
    }
    win.addEventListener('message', onMessage);

    function send(type, payload) {
      var msg = { ldd: LDD, type: type };
      if (payload) for (var k in payload) if (Object.prototype.hasOwnProperty.call(payload, k)) msg[k] = payload[k];
      try { if (frame && frame.contentWindow) frame.contentWindow.postMessage(msg, '*'); } catch (e) {}
      log('p2f', msg); return msg;
    }
    function ping(timeout) {
      timeout = timeout || 600;
      return new Promise(function (resolve) {
        var id = ++seq, done = false;
        var timer = setTimeout(function () { if (done) return; done = true; delete pending[id]; resolve(null); }, timeout);
        pending[id] = { resolve: function (rtt) { if (done) return; done = true; resolve(rtt); }, timer: timer };
        send('ping', { id: id, t: Date.now() });
      });
    }
    /* Synthesize a DOM event inside a same-origin (opaque) UE frame: the zero-protocol fallback. */
    function poke(kind, arg) {
      try {
        var doc = frame && frame.contentDocument, w = frame && frame.contentWindow;
        if (!doc || !w) return false;
        var target = doc.querySelector('canvas') || doc.body;
        var r = target.getBoundingClientRect();
        var base = { bubbles: true, cancelable: true, clientX: r.left + r.width / 2, clientY: r.top + r.height / 2, button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true };
        if (kind === 'click' || kind === 'activate') {
          var P = w.PointerEvent || w.MouseEvent;
          target.dispatchEvent(new P('pointerdown', base));
          target.dispatchEvent(new P('pointerup', base));
          target.dispatchEvent(new P('mousedown', base));
          target.dispatchEvent(new P('mouseup', base));
          target.dispatchEvent(new (w.MouseEvent || w.Event)('click', base));
        } else if (kind === 'key') {
          var key = (arg && arg.key) || 'Escape', code = (arg && arg.code) || key;
          var init = { key: key, code: code, bubbles: true, cancelable: true };
          target.dispatchEvent(new (w.KeyboardEvent || w.Event)('keydown', init));
          target.dispatchEvent(new (w.KeyboardEvent || w.Event)('keyup', init));
        } else return false;
        return true;
      } catch (e) { return false; }
    }
    function destroy() { win.removeEventListener('message', onMessage); }
    var api = { send: send, on: on, ping: ping, poke: poke, destroy: destroy, frame: frame };
    return api;
  }

  /* ---------------- child side (demo-frame.html, or any bridge-aware stage) ---------------- */
  function child(opts) {
    opts = opts || {};
    var win = opts.win || global;
    var target = opts.target !== undefined ? opts.target : (win.parent && win.parent !== win ? win.parent : null);
    var handlers = Object.create(null), log = opts.onLog || function () {};
    function on(evt, fn) { (handlers[evt] = handlers[evt] || []).push(fn); return api; }
    function emit(evt, d) {
      (handlers[evt] || []).forEach(function (fn) { try { fn(d); } catch (e) { console.error(e); } });
      if (evt !== '*') (handlers['*'] || []).forEach(function (fn) { try { fn(d); } catch (e) { console.error(e); } });
    }
    function send(type, payload) {
      if (!target) return null;
      var msg = { ldd: LDD, type: type };
      if (payload) for (var k in payload) if (Object.prototype.hasOwnProperty.call(payload, k)) msg[k] = payload[k];
      try { target.postMessage(msg, '*'); } catch (e) {}
      log('f2p', msg); return msg;
    }
    win.addEventListener('message', function (e) {
      var d = e.data; if (!isLdd(d)) return;
      if (target && e.source && e.source !== target) return;
      if (d.type === 'ping') { send('pong', { re: d.id, t: d.t }); return; }
      log('p2f', d); emit(d.type, d);
    });
    var api = { send: send, on: on };
    return api;
  }

  /* ---------------- engine pick: real Wasm stage when published, demo stage otherwise ---------------- */
  function query() { try { return new URLSearchParams(global.location.search); } catch (e) { return new URLSearchParams(''); } }
  function passKeys(drop) {
    var q = query(), out = [];
    PASS.forEach(function (k) { if (q.has(k) && drop.indexOf(k) === -1) out.push(k + '=' + encodeURIComponent(q.get(k))); });
    return out.join('&');
  }
  /* Returns Promise<{kind:'ue'|'demo', url}>.
     opts: { force:'ue'|'demo' (or ?engine=), mode:'qr'|'viz'|'page'|'idle', ue:'../Wasm/index.html', demo:'demo-frame.html', q:{extra demo query} } */
  function engine(opts) {
    opts = opts || {};
    var q = query(), forced = opts.force || q.get('engine') || '';
    var demoUrl = (opts.demo || 'demo-frame.html') + '?mode=' + encodeURIComponent(opts.mode || 'idle');
    if (opts.q) for (var k in opts.q) demoUrl += '&' + k + '=' + encodeURIComponent(opts.q[k]);
    if (forced === 'demo' || forced === '0') return Promise.resolve({ kind: 'demo', url: demoUrl });
    var ue = opts.ue || '../Wasm/index.html', extra = passKeys(['engine']);
    if (forced === 'ue' || forced === '1') return Promise.resolve({ kind: 'ue', url: ue + (extra ? '?' + extra : '') });
    var probe = ue + '?ldd-probe=' + Date.now();
    return new Promise(function (resolve) {
      var settled = false;
      function finish(ok) { if (settled) return; settled = true; resolve(ok ? { kind: 'ue', url: ue + (extra ? '?' + extra : '') } : { kind: 'demo', url: demoUrl }); }
      var timer = setTimeout(function () { finish(false); }, 2500);
      try {
        fetch(probe, { method: 'HEAD', cache: 'no-store' }).then(function (r) {
          clearTimeout(timer);
          var ct = (r.headers.get('content-type') || '').toLowerCase();
          finish(r.ok && (ct.indexOf('html') !== -1 || ct === ''));
        }).catch(function () { clearTimeout(timer); finish(false); });
      } catch (e) { clearTimeout(timer); finish(false); }
    });
  }

  global.LddBridge = {
    VERSION: VERSION, MSG_LDD: LDD,
    parent: parent, child: child, engine: engine, passKeys: passKeys, query: query,
    qrMatrix: qrMatrix, drawQrTile: drawQrTile, hashStr: hashStr
  };
})(window);
