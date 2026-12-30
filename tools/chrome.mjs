import { spawn } from 'node:child_process'; import { mkdtempSync, writeFileSync, rmSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path';
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
export async function open(url, { w = 1280, h = 960, out } = {}) {
  const prof = mkdtempSync(join(tmpdir(), 'ows-')), c = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${prof}`, `--window-size=${w},${h}`, '--no-first-run', '--mute-audio', '--autoplay-policy=no-user-gesture-required', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
  const port = await new Promise((r) => { let s = ''; c.stderr.on('data', (d) => { s += d; const m = s.match(/127\.0\.0\.1:(\d+)/); if (m) r(m[1]); }); });
  let page; for (let i = 0; i < 40 && !page; i++) { page = await fetch(`http://127.0.0.1:${port}/json`).then((r) => r.json()).then((l) => l.find((t) => t.type === 'page')).catch(() => null); if (!page) await sleep(100); }
  const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise((r) => { ws.onopen = r; }); let n = 0; const wait = new Map(), errors = [];
  ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id) { wait.get(m.id)?.(m); wait.delete(m.id); } else if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text); else if (m.method === 'Runtime.consoleAPICalled' && ['error', 'warning'].includes(m.params.type)) errors.push(m.params.args.map((a) => a.value || a.description).join(' ')); };
  const send = (method, params = {}) => new Promise((r) => { wait.set(++n, r); ws.send(JSON.stringify({ id: n, method, params })); });
  const js = async (expression) => { const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }); if (r.result.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description); return r.result.result.value; };
  const key = (code, type) => send('Input.dispatchKeyEvent', { type, code, key: code, windowsVirtualKeyCode: code === 'Escape' ? 27 : code.charCodeAt(3) || 13 });
  await send('Runtime.enable'); await send('Page.enable'); await send('Page.navigate', { url });
  return { send, js, key, errors, sleep, tap: async (k) => { await key(k, 'keyDown'); await sleep(70); await key(k, 'keyUp'); },
    until: async (e, s) => { for (let i = 0; i < s * 20; i++) { if (await js(e).catch(() => 0)) return true; await sleep(50); } return false; },
    shot: async (f) => { const r = await send('Page.captureScreenshot', { format: 'png' }); writeFileSync(out ? join(out, f) : f, Buffer.from(r.result.data, 'base64')); },
    close: async () => { ws.close(); c.kill("SIGKILL"); c.stderr.destroy(); setTimeout(() => process.exit(0), 600).unref(); await sleep(200); try { rmSync(prof, { recursive: true, force: true }); } catch { /* */ } } };
}
