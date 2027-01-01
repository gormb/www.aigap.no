#!/usr/bin/env node
// Loading posters for the Wasm experience iframes.
//
// For every redir row x<id> (the experience entries the reader opens) this loads the built
// Wasm page at its ?level=...&playerpos=... URL in a headless Chrome, waits until the game
// has drawn its first frames, blurs the canvas and saves a small JPEG to /i/x<id>.jpg.
// index_inframe.html shows /i/x<id>.jpg as a poster while it boots when the reader passes
// ?img=/i/x<id>.jpg (music.js Experience() does).
//
// Run through Build_LifeDemandDeath_JpegConstruction.cmd. Arguments:
//   all              build every missing x<id>.jpg (existing files are kept)
//   --overwrite      rebuild ALL x<id>.jpg, overwriting existing ones (alias -f)
//   x<id> [...]      build only those missing ids, e.g. "xod xbt"
//   (no arguments)   print usage. Environment:
//   LDD_POSTER_WIDTH, LDD_POSTER_HEIGHT, LDD_POSTER_BLUR, LDD_POSTER_QUALITY, LDD_POSTER_SETTLE,
//   LDD_POSTER_TIMEOUT, LDD_CHROME, LDD_CHROME_FLAGS

import http from 'node:http';
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..', '..', '..'); // www.aigap.no
const OUT = path.join(ROOT, 'i');

const WIDTH = Number(process.env.LDD_POSTER_WIDTH || 1250);
const HEIGHT = Number(process.env.LDD_POSTER_HEIGHT || 450); // 25:9 landscape, the on-page experience frame
const BLUR = Number(process.env.LDD_POSTER_BLUR || 2); // CSS px in the 1250x450 viewport
const QUALITY = Number(process.env.LDD_POSTER_QUALITY || 75);
const SETTLE_MS = Number(process.env.LDD_POSTER_SETTLE || 1500); // extra time after the PlayerStart move has been confirmed
const START_WAIT_MS = Number(process.env.LDD_POSTER_START_WAIT || 8000); // wait for the PlayerStart log line; if the page does not surface engine logs, this is the post-lift wait before the poster is taken
const TIMEOUT_MS = Number(process.env.LDD_POSTER_TIMEOUT || 180000);

const sleep = ms => new Promise(r => setTimeout(r, ms));
const log = (...a) => console.log('[jpeg]', ...a);

const USAGE = `Usage: Build_LifeDemandDeath_JpegConstruction.cmd [all | --overwrite | x<id> ...]

  all              Build every missing poster i/x<id>.jpg (existing files are skipped).
  --overwrite, -f  Rebuild ALL posters, overwriting existing i/x<id>.jpg (with x<id> args: overwrite those).
  x<id> [...]      Build only the listed missing posters, e.g. xod xbt.
  -h, --help       Show this help.

No arguments prints this help. Delete an i/x<id>.jpg to have just that one rebuilt.`;
const args = process.argv.slice(2).map(s => s.trim()).filter(Boolean);
if (!args.length) { console.log(USAGE); process.exit(0); }
let overwrite = false;
const only = [];
for (const a of args) {
  const l = a.toLowerCase();
  if (l === '-h' || l === '--help' || l === 'help') { console.log(USAGE); process.exit(0); }
  else if (l === '--overwrite' || l === '-f' || l === 'overwrite') overwrite = true;
  else if (l === 'all') { /* all ids */ }
  else if (a.startsWith('-')) { console.error(`Unknown option: ${a}\n\n${USAGE}`); process.exit(2); }
  else only.push(a);
}
const onlySet = only.length ? new Set(only.map(s => s.toLowerCase())) : null;

// ---------------------------------------------------------------- redir list
const dbjs = await fsp.readFile(path.join(ROOT, 'db.js'), 'utf8');
const sbUrl = (dbjs.match(/SUPABASE\s*=\s*\{[^}]*\burl\s*:\s*["']([^"']+)["']/) || [])[1];
const sbKey = (dbjs.match(/SUPABASE\s*=\s*\{[^}]*\bpublishableKey\s*:\s*["']([^"']+)["']/) || [])[1];
if (!sbUrl || !sbKey) throw new Error('SUPABASE url / publishableKey not found in db.js');
const rr = await fetch(`${sbUrl}/rest/v1/redir?select=id,url&id=like.x*`, {
  headers: { apikey: sbKey, Authorization: 'Bearer ' + sbKey },
});
if (!rr.ok) throw new Error(`redir fetch failed: HTTP ${rr.status} ${await rr.text()}`);
const rows = await rr.json();

const targets = new Map(); // id -> {id,url}
for (const r of rows) {
  const id = String(r.id || '').trim();
  if (!/^x[a-z0-9]+$/i.test(id)) continue;
  if (onlySet && !onlySet.has(id.toLowerCase())) continue;
  const url = String(r.url || '').trim();
  if (!url) continue;
  targets.set(id, { id, url });
}
if (onlySet) for (const id of onlySet) if (![...targets.keys()].some(k => k.toLowerCase() === id)) console.warn(`[jpeg] unknown redir id requested: ${id}`);
if (!targets.size) { console.error('[jpeg] no x<id> rows to build'); process.exit(1); }

// ---------------------------------------------------------------- static server (COOP/COEP like b/sw.js)
const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.json': 'application/json', '.wasm': 'application/wasm', '.gz': 'application/gzip',
  '.br': 'application/octet-stream', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp',
  '.svg': 'image/svg+xml', '.ico': 'image/x-icon', '.txt': 'text/plain; charset=utf-8', '.md': 'text/markdown; charset=utf-8',
};
const server = http.createServer((req, res) => {
  const headers = {
    'Cross-Origin-Opener-Policy': 'same-origin',
    'Cross-Origin-Embedder-Policy': 'credentialless',
    'Cross-Origin-Resource-Policy': 'cross-origin',
    'Cache-Control': 'public, max-age=3600',
  };
  const fail = code => { res.writeHead(code, headers); res.end(); };
  if (req.method !== 'GET' && req.method !== 'HEAD') return fail(405);
  let p;
  try { p = decodeURIComponent(new URL(req.url, 'http://localhost').pathname); } catch { return fail(400); }
  let file = path.normalize(path.join(ROOT, p));
  if (file !== ROOT && !file.startsWith(ROOT + path.sep)) return fail(403);
  let st;
  try { st = fs.statSync(file); if (st.isDirectory()) { file = path.join(file, 'index.html'); st = fs.statSync(file); } } catch { return fail(404); }
  headers['Content-Type'] = MIME[path.extname(file).toLowerCase()] || 'application/octet-stream';
  headers['Content-Length'] = st.size;
  res.writeHead(200, headers);
  if (req.method === 'HEAD') return res.end();
  fs.createReadStream(file).on('error', () => res.destroy()).pipe(res);
});
await new Promise((ok, bad) => { server.once('error', bad); server.listen(0, '127.0.0.1', ok); });
const PORT = server.address().port;
const BASE = `http://127.0.0.1:${PORT}`;

// Group by resolved scene so the same LVL/PS is only rendered once; the bytes are copied to every x<id> in the group.
const groups = new Map();
for (const { id, url } of targets.values()) {
  const u = new URL(url, BASE + '/');
  if (!/\/wasm\//i.test(u.pathname) || !/\.html?$/i.test(u.pathname)) { console.warn(`[jpeg] skip ${id}: not a Wasm page (${url})`); continue; }
  const q = u.searchParams;
  const level = q.get('level') || '';
  const ps = q.get('ps') || q.get('playerpos') || q.get('playerstart') || q.get('playerStart') || ('PS_' + (q.get('id') || ''));
  const key = `${u.pathname}|${level}|${ps}`;
  if (!groups.has(key)) groups.set(key, { url: u.href, ps, items: [] });
  groups.get(key).items.push(id);
}
// Only missing posters are produced: an existing i/x<id>.jpg is never overwritten (delete one to rebuild it).
fs.mkdirSync(OUT, { recursive: true });
const havePoster = id => { try { return fs.statSync(path.join(OUT, id + '.jpg')).size > 0; } catch { return false; } };
let skippedExisting = 0;
for (const [key, g] of groups) {
  const missing = overwrite ? g.items.slice() : g.items.filter(id => !havePoster(id));
  skippedExisting += g.items.length - missing.length;
  if (!missing.length) groups.delete(key); else g.write = missing;
}
log(`${targets.size} x-ids, ${groups.size} scene(s) to render, ${skippedExisting} already present (skipped${overwrite ? '' : '; use --overwrite to rebuild all'}), output ${OUT} (${WIDTH}x${HEIGHT}, blur ${BLUR}px, q${QUALITY})`);
if (!groups.size) {
  log('nothing missing – done');
  await new Promise(r => server.close(r));
  process.exit(0);
}

// ---------------------------------------------------------------- headless Chrome + CDP
const chromeExe = [
  process.env.LDD_CHROME,
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
  'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
].filter(Boolean).find(p => fs.existsSync(p));
if (!chromeExe) throw new Error('Chrome/Edge not found (set LDD_CHROME)');

const profile = await fsp.mkdtemp(path.join(os.tmpdir(), 'ldd-poster-'));
const extraFlags = (process.env.LDD_CHROME_FLAGS || '').split(/\s+/).filter(Boolean);
const chromeArgs = [
  '--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`,
  '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-networking',
  '--disable-sync', '--disable-translate', '--disable-component-update', '--metrics-recording-only', '--mute-audio',
  '--hide-scrollbars', '--force-device-scale-factor=1', `--window-size=${WIDTH},${HEIGHT}`,
  '--autoplay-policy=no-user-gesture-required', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader',
  ...extraFlags, 'about:blank',
];
let chromeErr = '';
const chrome = spawn(chromeExe, chromeArgs, { stdio: ['ignore', 'ignore', 'pipe'], windowsHide: true });
chrome.stderr.on('data', d => { chromeErr = (chromeErr + d).slice(-4000); });
chrome.on('error', e => { chromeErr += '\nspawn: ' + e.message; });

let cdp;
async function cleanup() {
  try { cdp?.close(); } catch {}
  try { chrome.kill(); } catch {}
  await new Promise(r => server.close(r));
  await sleep(400);
  try { await fsp.rm(profile, { recursive: true, force: true }); } catch {}
}

try {
  // Chrome writes the chosen debug port to DevToolsActivePort in the profile.
  let port = 0, wsPath = '';
  for (let i = 0; i < 200; i++) {
    try {
      const [a, b] = (await fsp.readFile(path.join(profile, 'DevToolsActivePort'), 'utf8')).trim().split(/\r?\n/);
      if (a && b) { port = Number(a); wsPath = b; break; }
    } catch {}
    if (chrome.exitCode !== null) throw new Error('Chrome exited early: ' + chromeErr.slice(-1000));
    await sleep(100);
  }
  if (!port) throw new Error('Chrome DevTools port not found: ' + chromeErr.slice(-1000));

  const ws = new WebSocket(`ws://127.0.0.1:${port}${wsPath}`);
  await new Promise((ok, bad) => { ws.onopen = ok; ws.onerror = () => bad(new Error('CDP websocket failed')); });
  let seq = 0;
  const pending = new Map();
  const engineLogs = []; // console output of the game page, for the LddPlayerStart lines
  ws.onmessage = ev => {
    const msg = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString());
    if (msg.id && pending.has(msg.id)) {
      const { ok, bad } = pending.get(msg.id); pending.delete(msg.id);
      if (msg.error) bad(new Error(`${msg.error.message} (${msg.error.code})`)); else ok(msg.result);
      return;
    }
    if (msg.method === 'Runtime.consoleAPICalled') {
      const text = (msg.params?.args || []).map(a => a.value !== undefined ? String(a.value) : (a.description || '')).join(' ');
      engineLogs.push(text); if (engineLogs.length > 3000) engineLogs.shift();
    } else if (msg.method === 'Log.entryAdded') {
      engineLogs.push(String(msg.params?.entry?.text || '')); if (engineLogs.length > 3000) engineLogs.shift();
    }
  };
  ws.onclose = () => { for (const { bad } of pending.values()) bad(new Error('CDP closed')); pending.clear(); };
  cdp = {
    send(method, params = {}, sessionId) {
      return new Promise((ok, bad) => {
        const id = ++seq; pending.set(id, { ok, bad });
        ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
      });
    },
    close() { try { ws.close(); } catch {} },
  };

  const { targetId } = await cdp.send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await cdp.send('Target.attachToTarget', { targetId, flatten: true });
  const send = (method, params) => cdp.send(method, params, sessionId);
  await send('Page.enable');
  await send('Runtime.enable');
  await send('Log.enable');
  await send('Emulation.setFocusEmulationEnabled', { enabled: true });
  await send('Emulation.setDeviceMetricsOverride', { width: WIDTH, height: HEIGHT, deviceScaleFactor: 1, mobile: false, screenWidth: WIDTH, screenHeight: HEIGHT });
  const evaluate = async (expression, awaitPromise = false) => {
    const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text || 'evaluate failed');
    return r.result?.value;
  };
  const stateExpr = `(()=>{const b=document.body,cv=document.getElementById('canvas');if(!b||!cv)return '';const d=b.dataset||{};return JSON.stringify({cover:d.cover||'',ready:d.ready||'',failed:b.classList.contains('failed'),hidden:!!(document.getElementById('cover')&&document.getElementById('cover').hidden)});})()`;

  const failures = [];
  let done = 0;
  for (const g of groups.values()) {
    done++;
    const first = g.write[0];
    const label = `${first}${g.write.length > 1 ? ` (+${g.write.length - 1})` : ''}`;
    const t0 = Date.now();
    try {
      log(`[${done}/${groups.size}] ${label} -> ${g.url.replace(BASE, '')}`);
      engineLogs.length = 0;
      const nav = await send('Page.navigate', { url: g.url });
      if (nav.errorText) throw new Error('navigate: ' + nav.errorText);
      let st = null;
      while (Date.now() - t0 < TIMEOUT_MS) {
        await sleep(400);
        try {
          const raw = await evaluate(stateExpr);
          if (!raw) continue;
          st = JSON.parse(raw);
          if (st.failed || st.cover === 'failed') {
            let msg = '';
            try { msg = await evaluate(`((document.getElementById('error-title')||{}).textContent||'')+' '+((document.getElementById('error-text')||{}).textContent||'')`); } catch {}
            throw new Error('engine failed: ' + String(msg).trim().slice(0, 300));
          }
          if (st.cover === 'lifted' || (st.cover === 'ready' && st.hidden)) break;
        } catch (e) {
          if (/engine failed/.test(e.message)) throw e;
          // navigation in progress / execution context replaced -> poll again
        }
      }
      if (!st) throw new Error('page never became ready');
      if (!(st.cover === 'lifted' || (st.cover === 'ready' && st.hidden))) throw new Error(`timeout after ${TIMEOUT_MS} ms (last cover=${st.cover || '?'})`);
      // The cover lifts at engine-ready, but the pawn is moved to the requested PlayerStart by
      // ULddPlayerStartSubsystem a little later. Wait for its log line so the poster shows the right start.
      if (g.ps) {
        const waitStart = Date.now();
        let confirmed = false;
        while (Date.now() - waitStart < START_WAIT_MS) {
          const lines = engineLogs.filter(l => l.includes('LddPlayerStart:'));
          if (lines.some(l => l.includes('moving the local player to PlayerStart') && l.includes(g.ps))) { confirmed = true; break; }
          const bad = lines.find(l => l.includes('no PlayerStart named') && l.includes(g.ps));
          if (bad) throw new Error(bad.slice(0, 240));
          await sleep(200);
        }
        if (confirmed) log(`    start confirmed: ${g.ps}`);
        else { const seen = engineLogs.filter(l => l.includes('LddPlayerStart:')).slice(-2).join(' | '); console.warn(`    start not confirmed by log for ${g.ps}${seen ? ' (seen: ' + seen + ')' : ''}`); }
      }
      await sleep(SETTLE_MS); // let the first frames settle

      // Hide every overlay, blur/scale the canvas (scale hides the blurred edges), then screenshot.
      const css = `html,body{background:#000!important}body>*:not(#canvas){display:none!important}`
        + `#canvas{filter:blur(${BLUR}px);transform:scale(1.03);transform-origin:50% 50%}`;
      await evaluate(`(()=>{const s=document.createElement('style');s.textContent=${JSON.stringify(css)};document.documentElement.appendChild(s);})()`);
      await sleep(250);
      const shot = await send('Page.captureScreenshot', { format: 'jpeg', quality: QUALITY, fromSurface: true, captureBeyondViewport: false });
      const buf = Buffer.from(shot.data, 'base64');
      if (!buf.length) throw new Error('empty screenshot');
      for (const id of g.write) {
        const file = path.join(OUT, id + '.jpg');
        const tmp = file + '.tmp';
        await fsp.writeFile(tmp, buf);
        await fsp.rename(tmp, file);
      }
      log(`    saved ${g.write.map(id => 'i/' + id + '.jpg').join(', ')} (${(buf.length / 1024).toFixed(1)} KB) in ${((Date.now() - t0) / 1000).toFixed(1)} s`);
    } catch (e) {
      failures.push({ ids: g.write, error: e.message });
      console.error(`    FAILED ${label}: ${e.message}`);
    }
  }
  log(`done: ${groups.size - failures.length}/${groups.size} scenes saved to i/`);
  if (failures.length) {
    for (const f of failures) console.error(`[jpeg] failed ${f.ids.join(', ')}: ${f.error}`);
    process.exitCode = 1;
  }
} catch (e) {
  console.error('[jpeg] fatal:', e.message);
  process.exitCode = 1;
} finally {
  await cleanup();
}
