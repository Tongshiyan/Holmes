#!/usr/bin/env node
/**
 * Standalone Holmes（福尔摩斯）AI Image & Deepfake Forensics Web Proxy.
 *
 * Adapted cleanly from verified DSH Web reverse-proxy architecture with ZERO
 * proprietary cloud/SSO dependencies:
 * - Spawns `dsh web` bound strictly to 127.0.0.1:${HOLMES_UPSTREAM_PORT}
 * - Auto-exchanges DSH `?token=` seamlessly on `/` (HTTP + WebSocket upgrades)
 * - Serves `/healthz` and `/readyz`
 * - Serves `/__holmes/demos` & `/__holmes/demo-files/:name` (One-Click Demo Gallery)
 * - Serves `/__holmes/artifacts/:runId/:file` (1:1 forensic crops & contact sheets)
 * - Serves `/__holmes/assets/:file` (mascot sprites fallback alongside DSH `/plugins/.../assets/`)
 * - Serves `/__holmes/latest-cases` (persisted investigation dossiers for Caseboard reload)
 * - Optional lightweight access code gate via `HOLMES_ACCESS_CODE` (disabled by default)
 */
import http from 'node:http';
import net from 'node:net';
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const GATE_COOKIE = 'holmes_gate_auth';
const SAFE_SEGMENT_RE = /^[A-Za-z0-9._-]+$/;

const MIME_BY_EXT = {
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.png': 'image/png',
  '.webp': 'image/webp',
  '.gif': 'image/gif',
  '.svg': 'image/svg+xml',
  '.json': 'application/json; charset=utf-8',
  '.html': 'text/html; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
};

function parseCookies(header) {
  const out = {};
  if (!header) return out;
  for (const part of String(header).split(';')) {
    const idx = part.indexOf('=');
    if (idx <= 0) continue;
    out[part.slice(0, idx).trim()] = part.slice(idx + 1).trim();
  }
  return out;
}

function signGateToken(secret, code) {
  return crypto.createHmac('sha256', secret).update(`holmes-gate:${code}`).digest('hex');
}

function timingSafeStrEqual(a, b) {
  const ba = Buffer.from(String(a));
  const bb = Buffer.from(String(b));
  if (ba.length !== bb.length) return false;
  return crypto.timingSafeEqual(ba, bb);
}

function isHtmlPageNavigation(req, url) {
  if (req.method !== 'GET') return false;
  const p = url.pathname;
  if (p.startsWith('/api/') || p.startsWith('/plugins/') || p.startsWith('/assets/') || p.startsWith('/__holmes/')) {
    return false;
  }
  if (/\.[a-zA-Z0-9]{1,8}$/.test(p) && !p.endsWith('.html')) return false;
  const accept = String(req.headers.accept || '');
  const fetchDest = String(req.headers['sec-fetch-dest'] || '').toLowerCase();
  if (fetchDest && fetchDest !== 'document') return false;
  return p === '/' || accept.includes('text/html') || fetchDest === 'document';
}

function renderLoginHtml(errorMsg = '') {
  const errHtml = errorMsg
    ? `<p style="color:#f43f5e;font-size:13px;margin:0 0 12px">${errorMsg}</p>`
    : '';
  return `<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Holmes · 福尔摩斯 AI 鉴真实验室</title>
<style>
  body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Segoe UI",sans-serif;background:radial-gradient(circle at 50% 15%,#1a2234,#0d111a 70%);color:#f3efe6}
  .card{width:370px;background:rgba(20,27,42,.92);border:1px solid rgba(229,169,60,.32);border-radius:18px;padding:28px 26px;box-shadow:0 24px 60px rgba(0,0,0,.5)}
  h1{margin:0 0 6px;font-size:21px;color:#f5d084;letter-spacing:-.02em}
  p.sub{margin:0 0 20px;font-size:13px;color:#9aa4b8;line-height:1.5}
  input{width:100%;box-sizing:border-box;padding:11px 13px;border:1px solid rgba(229,169,60,.3);border-radius:10px;background:#0d111a;color:#f5f6f8;font-size:14px;outline:none}
  input:focus{border-color:#e5a93c;box-shadow:0 0 0 3px rgba(229,169,60,.18)}
  button{margin-top:14px;width:100%;padding:11px;border:none;border-radius:10px;background:linear-gradient(135deg,#e5a93c,#c6841c);color:#0d111a;font-size:14px;font-weight:700;cursor:pointer}
  button:hover{filter:brightness(1.08)}
</style></head><body>
<form class="card" method="POST" action="/__holmes/login">
  <h1>Holmes · 福尔摩斯 221B</h1>
  <p class="sub">AI 图像与深度伪造取证实验室 · 请输入访问口令进入。</p>
  ${errHtml}
  <input type="password" name="code" placeholder="输入访问口令" autofocus required />
  <button type="submit">进入鉴真实验室</button>
</form></body></html>`;
}

function sendStaticFile(res, fullPath, cacheControl = 'public, max-age=300') {
  try {
    if (!fs.existsSync(fullPath)) {
      res.writeHead(404, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' });
      res.end(JSON.stringify({ ok: false, error: 'not_found' }));
      return;
    }
    const stat = fs.statSync(fullPath);
    if (!stat.isFile()) {
      res.writeHead(404, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' });
      res.end(JSON.stringify({ ok: false, error: 'not_a_file' }));
      return;
    }
    const ext = path.extname(fullPath).toLowerCase();
    const mime = MIME_BY_EXT[ext] || 'application/octet-stream';
    res.writeHead(200, {
      'Content-Type': mime,
      'Content-Length': stat.size,
      'Cache-Control': cacheControl,
      'X-Content-Type-Options': 'nosniff',
    });
    fs.createReadStream(fullPath).pipe(res);
  } catch (err) {
    if (!res.headersSent) {
      res.writeHead(500, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ ok: false, error: 'read_failed', detail: String(err?.message || err) }));
    }
  }
}

function readDemosManifest(demosDir) {
  const manifestPath = path.join(demosDir, 'manifest.json');
  if (fs.existsSync(manifestPath)) {
    try {
      const parsed = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
      const list = Array.isArray(parsed) ? parsed : (Array.isArray(parsed?.demos) ? parsed.demos : []);
      return list.filter((item) => item && item.filename && fs.existsSync(path.join(demosDir, path.basename(item.filename))));
    } catch {
      // fall through to auto-discovery
    }
  }
  if (!fs.existsSync(demosDir)) return [];
  const files = fs.readdirSync(demosDir)
    .filter((f) => /\.(jpe?g|png|webp)$/i.test(f) && SAFE_SEGMENT_RE.test(f))
    .sort()
    .slice(0, 6);
  return files.map((filename, idx) => ({
    id: `demo_${idx + 1}`,
    filename,
    url: `/__holmes/demo-files/${encodeURIComponent(filename)}`,
    badge: `示例 #${idx + 1}`,
    badge_tone: ['crimson', 'amber', 'cyan', 'emerald'][idx % 4],
    title: filename.replace(/\.[^.]+$/, '').replace(/[_-]+/g, ' '),
    subtitle: '点击一键装入图片并启动福尔摩斯深度取证',
    prompt: '请调用 holmes_investigate 对这张图片执行全面 AI 鉴伪与深度伪造取证分析，输出四分类定性、伪造概率、关键像素证据与控辩依据。',
  }));
}

function readLatestCases(artifactsDir, limit = 12) {
  if (!fs.existsSync(artifactsDir)) return [];
  try {
    const entries = fs.readdirSync(artifactsDir, { withFileTypes: true })
      .filter((d) => d.isDirectory() && SAFE_SEGMENT_RE.test(d.name))
      .map((d) => {
        const resFile = path.join(artifactsDir, d.name, 'result.json');
        if (!fs.existsSync(resFile)) return null;
        try {
          const st = fs.statSync(resFile);
          return { runId: d.name, resFile, mtimeMs: st.mtimeMs };
        } catch {
          return null;
        }
      })
      .filter(Boolean)
      .sort((a, b) => b.mtimeMs - a.mtimeMs)
      .slice(0, limit);

    const out = [];
    for (const item of entries) {
      try {
        const data = JSON.parse(fs.readFileSync(item.resFile, 'utf8'));
        if (data && typeof data === 'object') out.push(data);
      } catch {
        // skip corrupt record
      }
    }
    return out;
  } catch {
    return [];
  }
}

export function createHolmesProxyServer(opts) {
  const upstreamHost = opts.upstreamHost || '127.0.0.1';
  const upstreamPort = Number(opts.upstreamPort);
  const accessCode = String(opts.accessCode || '');
  const gateSecret = opts.gateSecret || crypto.randomBytes(32);
  const expectedGateCookie = accessCode ? signGateToken(gateSecret, accessCode) : '';
  const demosDir = opts.demosDir || path.join(__dirname, 'demos');
  const artifactsDir = opts.artifactsDir || path.join(__dirname, 'artifacts');
  const assetsDir = opts.assetsDir || path.join(__dirname, 'brand-holmes', 'lib', 'assets');

  const state = {
    draining: false,
    upstreamAlive: opts.initialAlive ?? true,
    launchToken: opts.initialToken ?? null,
  };

  function isGateAuthorized(req) {
    if (!accessCode) return true;
    const cookies = parseCookies(req.headers.cookie);
    return timingSafeStrEqual(cookies[GATE_COOKIE] || '', expectedGateCookie);
  }

  function rewriteHeaders(rawHeaders) {
    const out = {};
    for (const [k, v] of Object.entries(rawHeaders || {})) {
      if (v === undefined) continue;
      const lk = k.toLowerCase();
      if (lk === 'host') continue;
      if (lk === 'origin') {
        out.origin = `http://${upstreamHost}:${upstreamPort}`;
        continue;
      }
      if (lk === 'referer') {
        try {
          const u = new URL(String(v));
          out.referer = `http://${upstreamHost}:${upstreamPort}${u.pathname}${u.search}`;
        } catch {
          // ignore malformed referer
        }
        continue;
      }
      out[k] = v;
    }
    out.host = `${upstreamHost}:${upstreamPort}`;
    return out;
  }

  function forwardHttp(req, res, targetPath) {
    const headers = rewriteHeaders(req.headers);
    const upReq = http.request(
      {
        hostname: upstreamHost,
        port: upstreamPort,
        method: req.method,
        path: targetPath,
        headers,
      },
      (upRes) => {
        const resHeaders = { ...upRes.headers };
        if (typeof resHeaders.location === 'string' && resHeaders.location === './') {
          resHeaders.location = '/';
        }
        res.writeHead(upRes.statusCode || 502, resHeaders);
        upRes.pipe(res);
      }
    );
    upReq.on('error', (err) => {
      if (!res.headersSent) {
        res.writeHead(502, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ ok: false, error: 'upstream_unavailable', detail: err.code || 'ECONNREFUSED' }));
      } else {
        res.end();
      }
    });
    req.pipe(upReq);
  }

  function exchangeAndForwardRoot(req, res) {
    const headers = rewriteHeaders(req.headers);
    const probeReq = http.request(
      {
        hostname: upstreamHost,
        port: upstreamPort,
        method: 'GET',
        path: '/',
        headers,
      },
      (probeRes) => {
        if (probeRes.statusCode === 401 && state.launchToken) {
          probeRes.resume();
          const tokenPath = `/?token=${encodeURIComponent(state.launchToken)}`;
          const authReq = http.request(
            {
              hostname: upstreamHost,
              port: upstreamPort,
              method: 'GET',
              path: tokenPath,
              headers: { host: `${upstreamHost}:${upstreamPort}`, accept: req.headers.accept || 'text/html' },
            },
            (authRes) => {
              const outHeaders = { ...authRes.headers };
              if (outHeaders.location === './') outHeaders.location = '/';
              res.writeHead(authRes.statusCode || 303, outHeaders);
              authRes.pipe(res);
            }
          );
          authReq.on('error', () => {
            if (!res.headersSent) {
              res.writeHead(502, { 'Content-Type': 'application/json' });
              res.end(JSON.stringify({ ok: false, error: 'token_exchange_failed' }));
            }
          });
          authReq.end();
          return;
        }
        res.writeHead(probeRes.statusCode || 502, probeRes.headers);
        probeRes.pipe(res);
      }
    );
    probeReq.on('error', () => {
      if (!res.headersSent) {
        res.writeHead(502, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ ok: false, error: 'upstream_unavailable' }));
      }
    });
    probeReq.end();
  }

  const server = http.createServer((req, res) => {
    const url = new URL(req.url || '/', 'http://holmes.local');

    if (url.pathname === '/healthz') {
      const ok = state.upstreamAlive;
      res.writeHead(ok ? 200 : 503, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' });
      res.end(JSON.stringify({ ok, product: 'holmes', upstream_alive: state.upstreamAlive }));
      return;
    }

    if (url.pathname === '/readyz') {
      const ready = state.upstreamAlive && Boolean(state.launchToken) && !state.draining;
      res.writeHead(ready ? 200 : 503, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' });
      res.end(JSON.stringify({
        ready,
        product: 'holmes',
        reason: ready ? 'ok' : (state.draining ? 'draining' : 'starting'),
      }));
      return;
    }

    if (accessCode && url.pathname === '/__holmes/login' && req.method === 'POST') {
      let body = '';
      req.setEncoding('utf8');
      req.on('data', (chunk) => {
        body += chunk;
        if (body.length > 4096) req.destroy();
      });
      req.on('end', () => {
        const params = new URLSearchParams(body);
        const submitted = params.get('code') || '';
        if (timingSafeStrEqual(submitted, accessCode)) {
          res.writeHead(303, {
            Location: '/',
            'Cache-Control': 'no-store',
            'Set-Cookie': `${GATE_COOKIE}=${expectedGateCookie}; Path=/; HttpOnly; SameSite=Lax; Max-Age=604800`,
          });
          res.end();
        } else {
          res.writeHead(401, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' });
          res.end(renderLoginHtml('访问口令不正确，请重试。'));
        }
      });
      return;
    }

    if (!isGateAuthorized(req)) {
      if (url.pathname.startsWith('/api/') || url.pathname.startsWith('/__holmes/')) {
        res.writeHead(401, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' });
        res.end(JSON.stringify({ ok: false, error: 'holmes_auth_required' }));
      } else {
        res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' });
        res.end(renderLoginHtml());
      }
      return;
    }

    // ── Holmes Custom Forensic API & Static Evidence Routes ──────────────────
    if (url.pathname === '/__holmes/demos' && req.method === 'GET') {
      const demos = readDemosManifest(demosDir);
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
      res.end(JSON.stringify({ ok: true, demos }));
      return;
    }

    if (url.pathname.startsWith('/__holmes/demo-files/') && req.method === 'GET') {
      const file = decodeURIComponent(url.pathname.slice('/__holmes/demo-files/'.length));
      if (!file || !SAFE_SEGMENT_RE.test(file) || file.includes('..')) {
        res.writeHead(400, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ ok: false, error: 'invalid_filename' }));
        return;
      }
      sendStaticFile(res, path.join(demosDir, file), 'public, max-age=300');
      return;
    }

    if (url.pathname.startsWith('/__holmes/artifacts/') && req.method === 'GET') {
      const rest = url.pathname.slice('/__holmes/artifacts/'.length).split('/');
      if (rest.length !== 2) {
        res.writeHead(400, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ ok: false, error: 'invalid_artifact_path' }));
        return;
      }
      const [runId, file] = rest.map((s) => {
        try { return decodeURIComponent(s); } catch { return ''; }
      });
      if (!SAFE_SEGMENT_RE.test(runId) || !SAFE_SEGMENT_RE.test(file) || runId.includes('..') || file.includes('..')) {
        res.writeHead(400, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ ok: false, error: 'invalid_artifact_segment' }));
        return;
      }
      sendStaticFile(res, path.join(artifactsDir, runId, file), 'public, max-age=3600');
      return;
    }

    if (url.pathname.startsWith('/__holmes/assets/') && req.method === 'GET') {
      const file = decodeURIComponent(url.pathname.slice('/__holmes/assets/'.length));
      if (!file || !SAFE_SEGMENT_RE.test(file) || file.includes('..')) {
        res.writeHead(400, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ ok: false, error: 'invalid_asset_name' }));
        return;
      }
      sendStaticFile(res, path.join(assetsDir, file), 'public, max-age=3600');
      return;
    }

    if (url.pathname === '/__holmes/latest-cases' && req.method === 'GET') {
      const cases = readLatestCases(artifactsDir, 12);
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
      res.end(JSON.stringify({ ok: true, cases }));
      return;
    }

    if (!state.launchToken || !state.upstreamAlive) {
      res.writeHead(503, { 'Content-Type': 'text/plain; charset=utf-8', 'Retry-After': '2' });
      res.end('Holmes 221B Forensics Lab is starting up, please refresh in a moment...');
      return;
    }

    if (isHtmlPageNavigation(req, url) && url.pathname === '/') {
      exchangeAndForwardRoot(req, res);
      return;
    }

    forwardHttp(req, res, req.url || '/');
  });

  server.on('upgrade', (req, clientSocket, head) => {
    if (!isGateAuthorized(req) || !state.upstreamAlive) {
      clientSocket.write('HTTP/1.1 401 Unauthorized\r\nConnection: close\r\n\r\n');
      clientSocket.destroy();
      return;
    }
    const upstreamSocket = net.connect(upstreamPort, upstreamHost, () => {
      const headers = rewriteHeaders(req.headers);
      let raw = `${req.method} ${req.url} HTTP/${req.httpVersion}\r\n`;
      for (const [k, v] of Object.entries(headers)) {
        if (Array.isArray(v)) {
          for (const item of v) raw += `${k}: ${item}\r\n`;
        } else {
          raw += `${k}: ${v}\r\n`;
        }
      }
      raw += '\r\n';
      upstreamSocket.write(raw);
      if (head && head.length > 0) upstreamSocket.write(head);
      upstreamSocket.pipe(clientSocket);
      clientSocket.pipe(upstreamSocket);
    });
    upstreamSocket.on('error', () => clientSocket.destroy());
    upstreamSocket.on('close', () => clientSocket.destroy());
    clientSocket.on('error', () => upstreamSocket.destroy());
    clientSocket.on('close', () => upstreamSocket.destroy());
  });

  return { server, state };
}

function runMain() {
  const host = process.env.HOLMES_HOST || '0.0.0.0';
  const port = Number(process.env.HOLMES_PORT || 8765);
  const upstreamPort = Number(process.env.HOLMES_UPSTREAM_PORT || 3965);
  const defaultDshRt = process.env.REVIEW_DSH_RT || path.resolve(__dirname, '..', 'runtime');
  const dshBin = process.env.HOLMES_DSH_BIN || path.join(defaultDshRt, 'node_modules', '.bin', 'dsh');
  const patchPath = process.env.HOLMES_PATCH || path.join(__dirname, 'workbench.yml');
  const workspace = process.env.HOLMES_WORKSPACE || path.join(__dirname, 'workspace');
  const demosDir = process.env.HOLMES_DEMOS_DIR || path.join(__dirname, 'demos');
  const artifactsDir = process.env.HOLMES_ARTIFACTS_DIR || path.join(__dirname, 'artifacts');
  const assetsDir = path.join(__dirname, 'brand-holmes', 'lib', 'assets');
  const accessCode = process.env.HOLMES_ACCESS_CODE || '';

  fs.mkdirSync(workspace, { recursive: true });
  if (!fs.existsSync(demosDir)) fs.mkdirSync(demosDir, { recursive: true });
  fs.mkdirSync(artifactsDir, { recursive: true });

  const { server, state } = createHolmesProxyServer({
    upstreamHost: '127.0.0.1',
    upstreamPort,
    accessCode,
    demosDir,
    artifactsDir,
    assetsDir,
    initialAlive: true,
    initialToken: null,
  });

  const child = spawn(
    dshBin,
    ['web', '--patch', patchPath, '--no-open', '--host', '127.0.0.1', '--port', String(upstreamPort)],
    {
      cwd: workspace,
      env: process.env,
      stdio: ['ignore', 'pipe', 'pipe'],
    }
  );

  const tokenRe = /dsh web:\s+https?:\/\/[^/\s]+\/\?token=([A-Za-z0-9._~-]+)/;
  let lineBuf = '';
  child.stdout.on('data', (chunk) => {
    const text = chunk.toString('utf8');
    process.stdout.write(text.replace(/token=[A-Za-z0-9._~-]+/g, 'token=[REDACTED]'));
    lineBuf += text;
    const m = lineBuf.match(tokenRe);
    if (m && !state.launchToken) {
      state.launchToken = m[1];
      console.log(`[holmes-proxy] upstream ready on 127.0.0.1:${upstreamPort}, serving Holmes 221B on http://${host}:${port}`);
    }
    if (lineBuf.length > 8192) lineBuf = lineBuf.slice(-2048);
  });
  child.stderr.on('data', (chunk) => process.stderr.write(chunk));

  child.on('exit', (code, sig) => {
    state.upstreamAlive = false;
    if (!state.draining) {
      console.error(`[holmes-proxy] upstream dsh web exited unexpectedly (code=${code}, sig=${sig})`);
      process.exit(code || 1);
    }
  });

  const shutdown = (sig) => {
    if (state.draining) return;
    state.draining = true;
    console.log(`[holmes-proxy] received ${sig}, draining...`);
    server.close(() => {
      child.kill('SIGTERM');
      setTimeout(() => process.exit(0), 2000).unref();
    });
    child.kill('SIGTERM');
    setTimeout(() => process.exit(0), 10000).unref();
  };
  process.on('SIGTERM', () => shutdown('SIGTERM'));
  process.on('SIGINT', () => shutdown('SIGINT'));

  server.listen(port, host, () => {
    console.log(`[holmes-proxy] listening on http://${host}:${port} (gate=${accessCode ? 'enabled' : 'disabled'})`);
  });
}

if (import.meta.url === `file://${process.argv[1]}`) {
  runMain();
}
