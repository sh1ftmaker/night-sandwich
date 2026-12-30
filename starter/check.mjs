// Plays the game by itself in hidden Chromes, three parts side by side, and says what works: node tools/check.mjs [folder for pictures] [walk | people | look]
// Real key presses, real physics. Written for the starter game; change it along with game/main.js.
import { spawn } from 'node:child_process'; import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join, dirname } from 'node:path'; import { fileURLToPath } from 'node:url';
const root = join(dirname(fileURLToPath(import.meta.url)), '..'), out = process.argv[2] || join(tmpdir(), 'ps1-check'), part = process.argv[3], nr = ['walk', 'people', 'look'].indexOf(part), PORT = 8861 + nr, DBG = 9361 + nr, sleep = (ms) => new Promise((r) => setTimeout(r, ms)); mkdirSync(out, { recursive: true });
if (!part) { const all = await Promise.all(['walk', 'people', 'look'].map((p) => new Promise((r) => { let s = ''; const c = spawn(process.execPath, [fileURLToPath(import.meta.url), out, p]); c.stdout.on('data', (d) => { s += d; }); c.stderr.on('data', (d) => { s += d; }); c.on('close', (e) => { console.log(`-- ${p}\n${s.trim()}`); r(e); }); }))); process.exit(all.some(Boolean) ? 1 : 0); }
const prof = mkdtempSync(join(tmpdir(), 'ps1-prof-')), web = spawn('sh', [join(root, 'serve.sh'), String(PORT)], { stdio: 'ignore' });
const chrome = spawn(process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', `--remote-debugging-port=${DBG}`, `--user-data-dir=${prof}`, '--window-size=1280,960', '--no-first-run', '--mute-audio', 'about:blank'], { stdio: 'ignore' });
let bad = 0; const errors = [];
try {
  let page; for (let i = 0; i < 60 && !page; i++) { await sleep(250); page = await fetch(`http://127.0.0.1:${DBG}/json`).then((r) => r.json()).then((l) => l.find((t) => t.type === 'page')).catch(() => null); }
  const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise((r) => { ws.onopen = r; }); let n = 0; const wait = new Map();
  ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id) { wait.get(m.id)?.(m); wait.delete(m.id); } else if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text); else if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push(m.params.args.map((a) => a.value || a.description).join(' ')); };
  const send = (method, params = {}) => new Promise((r) => { wait.set(++n, r); ws.send(JSON.stringify({ id: n, method, params })); });
  const js = async (expression) => { const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }); if (r.result.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description); return r.result.result.value; };
  const key = (code, type) => send('Input.dispatchKeyEvent', { type, code, key: code, windowsVirtualKeyCode: code === 'Escape' ? 27 : code.charCodeAt(3) || 13 }), tap = async (code) => { await key(code, 'keyDown'); await sleep(80); await key(code, 'keyUp'); };
  const shot = async (name) => { const r = await send('Page.captureScreenshot', { format: 'png' }); writeFileSync(join(out, `${name}.png`), Buffer.from(r.result.data, 'base64')); };
  const until = async (e, s) => { for (let i = 0; i < s * 10; i++) { if (await js(e)) return true; await sleep(100); } return false; }, say = (ok, what) => { if (!ok) bad++; console.log(ok ? 'ok   ' : 'FAIL ', what); };
  const at = (b) => js(`(()=>{const b=game.${b};return {x:b.pos[0],y:b.pos[1],z:b.pos[2],hip:b.buf[1]-b.floor,down:b.down,speed:b.speed,kind:b.kind}})()`), put = (b, x, z, yaw) => js(`(()=>{const b=game.${b};b.place(${x},${z},${yaw});b.want=b.wish=null;b.face=${yaw};if(b===game.player)game.stage.cam.yaw=${yaw}})()`);
  await send('Runtime.enable'); await send('Page.enable'); await send('Page.navigate', { url: `http://127.0.0.1:${PORT}/?look` });

  say(await until('globalThis.game?.ready && game.stage.cast.every(b=>b.have)', 60), 'the people wake up'); await sleep(1500); if (part === 'look') await shot('1-title'); await tap('Enter'); await sleep(2000); say(await js('game.screen') === 'play', 'start');
  say(await js('game.stage.cast.every(b=>!b.down)'), 'everybody stands'); if (part === 'look') await shot('2-play');
  let a, b; await js('globalThis.paths=game.stage.cast.map(b=>b.path);globalThis.foe=game.stage.cast.find(b=>b.path)');
  if (part !== 'look') { await js('game.stage.cast.forEach((b,i)=>{if(b.path){b.path=null;b.place(-13+i*2,-7,0)}})'); await sleep(300); } // nobody wanders into the measurements

  if (part === 'walk') {
    a = await at('player'); const trace = []; await key('KeyW', 'keyDown'); for (let i = 0; i < 12; i++) { await sleep(300); b = await at('player'); trace.push(b.speed.toFixed(1)); } await key('KeyW', 'keyUp'); say(Math.hypot(b.x - a.x, b.z - a.z) > 3, `walks ${Math.hypot(b.x - a.x, b.z - a.z).toFixed(1)} m in 3.6 s, m/s on the way ${trace.join(' ')}`);
    await put('player', 0, -13, Math.PI); await sleep(1500); await key('KeyW', 'keyDown'); say(await until('game.player.pos[1] > 1.1', 16), 'up the ramp'); await sleep(600); await key('KeyW', 'keyUp'); await sleep(900); b = await at('player'); say(!b.down && b.hip > 0.8, `stands on the terrace at ${b.y.toFixed(2)} m, hips ${b.hip.toFixed(2)} m over it`); await shot('3-terrace');
    await put('player', 13, 10, Math.PI / 2); await sleep(1200); await key('KeyW', 'keyDown'); await sleep(2500); await key('KeyW', 'keyUp'); b = await at('player'); say(b.x < 16.1, `a house stops them: x ${b.x.toFixed(2)}, its front at 16`);
  }
  if (part === 'people') {
    const F = 'stage.cast.find(b=>b===foe)', apart = () => js('Math.hypot(foe.pos[0]-game.player.pos[0],foe.pos[2]-game.player.pos[2])');
    await put('player', -1, 11, -Math.PI / 2); await put(F, -2.5, 11, Math.PI / 2); await sleep(1800); await js('foe.go(0,Math.PI/2,.03)'); await shot('4-before-push'); const d0 = await apart(); await tap('KeyF'); let far = d0; for (let i = 0; i < 15; i++) { await sleep(100); far = Math.max(far, await apart()); } say(far - d0 > 0.25, `a push moves them: ${d0.toFixed(2)} to ${far.toFixed(2)} m`); await shot('5-pushed');
    await js("game.stage.phys.impulse(foe.id,'torso',[-420,40,0])"); say(await until('foe.down', 3), 'a hard one knocks them down'); await sleep(500); await shot('5-down'); say(await until('!foe.down', 15), 'and they get up by themselves'); await sleep(800);
    await js('(()=>{const b=foe,p=game.player;b.place(p.pos[0]-1.6,p.pos[2],Math.PI/2)})()'); await sleep(1600); await tap('KeyE'); await sleep(400); say(await js('!!game.talk'), 'talk opens'); await sleep(2600); await shot('6-talk');
    await tap('KeyS'); await tap('KeyE'); await sleep(1200); await tap('KeyE'); await sleep(200); say(await js('!game.talk'), 'talk ends'); say(await until('game.player.moveT > 0', 4), 'dances'); await sleep(1500); await shot('7-dance');
  }
  if (part === 'look') {
    await tap('Escape'); await sleep(400); await shot('8-menu'); await tap('Escape'); await put('player', -4.5, -3.5, Math.PI); await sleep(2500); await shot('9-big'); b = await at('big'); say(b.kind === 'mascot' && !b.down && b.hip > 0.9, `the big body stands, hips ${b.hip.toFixed(2)} m`);
    for (let i = 0; i < 4; i++) { await js(`game.stage.cam.shot=()=>({eye:[14*Math.sin(${i}*1.571),5,14*Math.cos(${i}*1.571)],at:[0,2,0]})`); await sleep(1400); await shot(`a-round-${i}`); }
    await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 2, mobile: true }); await js('game.stage.cam.shot=null'); await sleep(1800); await shot('d-phone');
  }
  console.log('     ', await js('`${Math.round(game.stage.fps)} pictures a second, ${Math.round(game.stage.g.tris)} triangles`')); await js("game.stage.snd.on") || say(false, 'sound');
  if (part === 'look') { await send('Emulation.clearDeviceMetricsOverride'); await send('Page.navigate', { url: `http://127.0.0.1:${PORT}/view.html` }); await sleep(1500); await shot('b-figures'); await js("cast.sheet(['man','woman','coat'],'step')"); await shot('c-figures-step'); }
  say(!errors.length, `no errors${errors.length ? `: ${errors.slice(0, 5).join('\n')}` : ''}`);
} catch (e) { bad++; console.log('FAIL ', e.stack, errors); } finally { chrome.kill(); web.kill(); await sleep(500); try { rmSync(prof, { recursive: true, force: true }); } catch { /* still closing */ } }
console.log(`${bad ? `${bad} failed` : 'all well'}. Pictures: ${out}`); process.exit(bad ? 1 : 0);
