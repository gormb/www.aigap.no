/* spotify-music.js - Spotify-lyd i basm (UE5.9 → WASM-bygget i b/Ue/LddMin_Pack/Wasm).
 *
 * Selvstendig lag som legges ved sida av de andre wasm-*.js-filene og lastes fra
 * index.html/index_notest.html rett før </body>:
 *     <script src="spotify-music.js" defer></script>
 * publish_wasm.ps1 gjør dette automatisk ved hver publisering, så laget overlever nye bygg.
 *
 * Konfigurasjon, i prioritert rekkefølge:
 *   1) window.__spotifyMusic = {...} (sett før denne fila lastes)
 *   2) spotify-music.json ved sida av index.html:
 *        { "defaultR": "rldd",
 *          "supabase": { "url": "https://<prosjekt>.supabase.co", "publishableKey": "sb_publishable_…" },
 *          "radios": [ { "id": "rldd", "title": "Life Demanded Death Radio", "url": "https://open.spotify.com/playlist/…" } ] }
 *   3) cfg-raden id='spotify_music' i Supabase (samme JSON) - hentes med nøkkelen fra (2) eller den innebygde.
 *
 * Valg av spilleliste: ?book=LifeDemandedDeath  eller  #rldd  eller  ?r=rldd.
 * Valget huskes i localStorage. Uten konfigurasjon vises ingen knapp.
 */
(function () {
  'use strict';
  var PUBLIC = { url: 'https://nlxtqmsghslwgbndxboe.supabase.co', publishableKey: 'sb_publishable_H1UyOW06sr_Y6TkCai5OjQ_5rkdhfdO' };
  var LS = 'spm.key';

  var bookKey = function (b) { return 'r' + String(b || '').split(/(?=[A-Z])/).map(function (w) { return w[0] || ''; }).join('').toLowerCase(); };
  var embed = function (u) { return String(u || '').replace('open.spotify.com/', 'open.spotify.com/embed/').replace('https://open.spotify.com/embed/embed/', 'https://open.spotify.com/embed/'); };

  var cfg = null;
  function loadCfg(cb) {
    if (window.__spotifyMusic) { cfg = window.__spotifyMusic; return cb(); }
    fetch('spotify-music.json', { cache: 'no-store' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .catch(function () { return null; })
      .then(function (j) {
        if (j) { cfg = j; return cb(); }
        var sc = PUBLIC;
        fetch(sc.url + '/rest/v1/cfg?id=eq.spotify_music&select=val', { headers: { apikey: sc.publishableKey, Authorization: 'Bearer ' + sc.publishableKey } })
          .then(function (r) { return r.ok ? r.json() : null; })
          .catch(function () { return null; })
          .then(function (rows) {
            var v = rows && rows[0] && rows[0].val;
            if (v) { try { cfg = JSON.parse(v); } catch (e) {} }
            if (cfg && !cfg.supabase) cfg.supabase = sc;
            cb();
          });
      });
  }

  function pick() {
    var q = new URLSearchParams(location.search);
    var h = (location.hash || '').replace(/^#/, '');
    try { var s = localStorage.getItem(LS); if (s) h = h || s; } catch (e) {}
    return q.get('r') || h || (q.get('book') ? bookKey(q.get('book')) : '') || (cfg && cfg.defaultR) || '';
  }

  function mount() {
    if (!cfg || !cfg.radios || !cfg.radios.length) return;
    var cur = pick();
    if (!cfg.radios.some(function (r) { return r.id === cur; })) cur = cfg.radios[0].id;

    var css = document.createElement('style');
    css.textContent =
      '#spmBtn{position:fixed;right:14px;bottom:14px;z-index:2147483000;width:52px;height:52px;border:0;border-radius:50%;' +
      'background:#1db954;color:#fff;font-size:26px;line-height:52px;text-align:center;cursor:pointer;box-shadow:0 3px 12px rgba(0,0,0,.4)}' +
      '#spmBtn:hover{transform:scale(1.06)}' +
      '#spmOv{position:fixed;inset:0;z-index:2147483001;display:none;align-items:center;justify-content:center;background:rgba(0,0,0,.6)}' +
      '#spmOv.on{display:flex}' +
      '#spmBox{background:#111;color:#eee;border-radius:12px;padding:10px;width:min(92vw,460px);font:14px system-ui,sans-serif}' +
      '#spmBox header{display:flex;gap:8px;align-items:center;margin-bottom:8px}' +
      '#spmBox select{flex:1;min-width:0;padding:4px}' +
      '#spmBox iframe{width:100%;height:352px;border:0;border-radius:8px}' +
      '#spmBox button{background:#333;color:#eee;border:1px solid #555;border-radius:6px;padding:4px 8px;cursor:pointer}';
    document.head.appendChild(css);

    var btn = document.createElement('button');
    btn.id = 'spmBtn'; btn.type = 'button'; btn.title = 'Spotify - musikk til boken'; btn.textContent = '\uD83C\uDFB5';
    var ov = document.createElement('div'); ov.id = 'spmOv';
    var box = document.createElement('div'); box.id = 'spmBox';
    var bar = document.createElement('header');
    var sel = document.createElement('select');
    cfg.radios.forEach(function (r) { var o = document.createElement('option'); o.value = r.id; o.textContent = r.title || r.id; sel.appendChild(o); });
    sel.value = cur;
    var close = document.createElement('button'); close.type = 'button'; close.textContent = '\u2715';
    var frame = document.createElement('iframe');
    frame.allow = 'autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture';
    frame.loading = 'lazy';
    bar.appendChild(sel); bar.appendChild(close); box.appendChild(bar); box.appendChild(frame);
    ov.appendChild(box); document.body.appendChild(btn); document.body.appendChild(ov);

    function show(id) {
      var r = cfg.radios.filter(function (x) { return x.id === id; })[0] || cfg.radios[0];
      frame.src = embed(r.url);
      try { localStorage.setItem(LS, r.id); } catch (e) {}
    }
    sel.addEventListener('change', function () { show(sel.value); });
    close.addEventListener('click', function () { ov.classList.remove('on'); frame.src = 'about:blank'; });
    ov.addEventListener('mousedown', function (e) { if (e.target === ov) close.click(); });
    btn.addEventListener('click', function () {
      var on = ov.classList.toggle('on');
      if (on) show(sel.value); else frame.src = 'about:blank';
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { loadCfg(mount); });
  else loadCfg(mount);
})();
