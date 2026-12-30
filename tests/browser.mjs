// node tests/browser.mjs [크롬 경로]   진짜 서버와 화면 없는 Chrome으로 '노을 코트'를 열어 수업에서 할 일을 차례로 해 본다. 원본은 건드리지 않고 임시 사본을 쓴다.
// 작품 열기 → 편집본 → 카메라 단추 → 인물에게 말로 부탁(가짜 claude) → 되돌리기 → MP4 내보내기. 결과는 exports/browser/ 에 남는다.
import assert from 'node:assert';
import { spawn, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(path.dirname(fileURLToPath(import.meta.url))), win = process.platform === 'win32', out = path.join(root, 'exports/browser'), sleep = ms => new Promise(r => setTimeout(r, ms));
const exe = process.argv[2] ?? process.env.CHROME ?? (win ? 'C:/Program Files/Google/Chrome/Application/chrome.exe' : process.platform === 'darwin' ? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' : 'google-chrome');
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), '블록 아웃 ')), dir = path.join(tmp, '새 폴더'), bin = path.join(tmp, 'bin'), port = 20000 + Math.floor(Math.random() * 20000), url = `http://127.0.0.1:${port}/`; fs.mkdirSync(bin); fs.mkdirSync(out, { recursive: true });
fs.cpSync(root, dir, { recursive: true, filter: f => !/[\\/](\.git|exports|\.history|\.bake|\.studio|__pycache__|notes|notes\.json)$/.test(f) });

const film = path.join(dir, 'films/sunset-court/film.json'); fs.writeFileSync(film, JSON.stringify({ ...JSON.parse(fs.readFileSync(film, 'utf8')), width: 480, height: 270 })); // 그래픽 카드가 없는 컴퓨터에서도 금방 끝나게

// 가짜 claude: 도하람을 앞으로 옮기라는 답을 준다. 받은 말과 그림이 왔는지 적어 둔다
fs.writeFileSync(path.join(tmp, 'shot'), 's1');
fs.writeFileSync(path.join(bin, 'fake.py'), `import json, os, sys
a = sys.argv[1:]; up = lambda n: os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', n)
if a[0] == 'auth': sys.exit(0)
said = sys.stdin.buffer.read().decode('utf-8'); json.loads(a[a.index('--json-schema') + 1]); open(up('said'), 'w', encoding='utf-8').write(said + '\\nPICTURE ' + str(os.path.exists('frame.jpg')))
print(json.dumps(dict(is_error=False, structured_output=dict(kind='edit', reply='첫 컷의 내용을 바꿨습니다.', ops=[dict(op='set', path=f"scene/s1/shots/{open(up('shot')).read()}/action", value=json.dumps('위에서 쿵 하고 떨어진다'))]))))
`);
fs.writeFileSync(path.join(bin, 'claude.cmd'), '@python "%~dp0fake.py" %*\r\n'); fs.writeFileSync(path.join(bin, 'claude'), '#!/bin/sh\nexec python3 "$(dirname "$0")/fake.py" "$@"\n', { mode: 0o755 });

const env = { ...process.env, PATH: bin + path.delimiter + process.env.PATH }, args = ['--no-open', '--no-page', '--port', String(port)];
const server = process.env.STUDIO_RUN ? spawn(process.env.STUDIO_RUN, [dir, bin, ...args], { stdio: 'inherit' }) : win ? spawn(`"${path.join(dir, 'studio.cmd')}" ${args.join(' ')}`, { env, shell: true, stdio: 'inherit' }) : spawn(path.join(dir, 'studio'), args, { env, stdio: 'inherit' });
const call = async (p, body) => { const r = await fetch(url + p, body ? { method: 'POST', headers: { 'X-Studio': '1', 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {}); const j = await r.json(); assert(r.ok, `${p}: ${j.error}`); return j; };
const until = async (f, what, n = 300) => { for (let i = 0; i < n; i++) { try { const v = await f(); if (v) return v; } catch { /* 아직 */ } await sleep(100); } throw new Error(`끝나지 않음: ${what}`); };
let chrome, code = 0, state; const began = Date.now(), step = t => console.log(`✓ ${t} (${Math.round((Date.now() - began) / 1000)}초)`);
try {
  await until(() => call('api/hello', {}), '서버 켜기', 200); await call('api/lang', { lang: 'ko' }); await call('api/film', { open: 'sunset-court' }); step('서버 켜기');
  chrome = spawn(exe, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${path.join(tmp, 'profile')}`, '--no-first-run', '--window-size=1440,900', '--mute-audio', '--enable-unsafe-swiftshader', ...(process.env.CHROME_ARGS ?? '').split(' ').filter(Boolean), url], { stdio: 'ignore' });
  const active = path.join(tmp, 'profile/DevToolsActivePort'), dev = await until(() => fs.readFileSync(active, 'utf8').split('\n')[0], 'Chrome 켜기'), page = await until(async () => (await (await fetch(`http://127.0.0.1:${dev}/json`)).json()).find(p => p.type === 'page' && p.url.startsWith(url)), '화면 열기');
  const ws = new WebSocket(page.webSocketDebuggerUrl), wait = new Map(), errors = []; let n = 0; await new Promise(r => { ws.onopen = r; });
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) { wait.get(m.id)(m); wait.delete(m.id); } else if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text); };
  const cdp = (method, params = {}) => new Promise((ok, no) => { wait.set(++n, m => m.error ? no(new Error(m.error.message)) : ok(m.result)); ws.send(JSON.stringify({ id: n, method, params })); });
  const run = async js => { const r = await cdp('Runtime.evaluate', { expression: `(async () => { ${js} })()`, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text); return r.result.value; };
  const shot = async name => { const { data } = await cdp('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(out, `${name}.png`), Buffer.from(data, 'base64')); };
  const click = text => run(`const b = [...document.querySelectorAll('button')].find(b => b.offsetParent && b.textContent.trim().startsWith(${JSON.stringify(text)})); if (!b) throw new Error('단추 없음: ' + ${JSON.stringify(text)}); b.click();`);
  state = async () => ({ errors, page: await run(`return { ready: document.readyState, studio: !!window.studio, film: !!window.studio?.A.film, toast: document.getElementById('toast')?.textContent, slow: performance.getEntriesByType('resource').length }`) });
  await cdp('Runtime.enable'); await cdp('Page.enable');
  await until(() => run(`return window.studio?.A.film && document.getElementById('film-name').textContent`), '작품 그리기', 900); await sleep(1500);
  const S = await call('api/state'); assert.equal(await run('return studio.S.id'), 'sunset-court'); assert.equal(await run('return document.querySelectorAll("[data-go]").length'), 4); await shot('1_노을코트'); step(`'노을 코트' 열기: 씬 4개`);
  if (win || process.env.STUDIO_RUN) { await run(`document.getElementById('films').click()`); const s = await until(() => run(`return document.getElementById('films-dlg').textContent`), '작품 목록'); assert.match(s, /이 PC의 아래 폴더/); assert.match(s, /파일 탐색기에서 보기/); await shot('1b_작품목록'); await run(`document.getElementById('films-dlg').close()`); step('Windows 말로 바뀐 안내'); }
  await click('편집본'); await until(() => run('return studio.A.cut && document.querySelectorAll("#clips .clip").length'), '편집본'); assert.equal(await run('return document.querySelectorAll("#clips .clip").length'), 25); await sleep(800); await shot('2_편집본'); step('편집본: 컷 25개');

  const first = S.scenes.s1.shots[0].id, load = async () => (await call('api/state')).scenes.s1.shots[0]; fs.writeFileSync(path.join(tmp, 'shot'), first);
  await run(`await studio.setMode('scene'); await studio.open('s1', 0.2);`); await click('카메라'); await sleep(300); const before = JSON.stringify((await load()).camera);
  await click('위에서'); await until(async () => JSON.stringify((await load()).camera) !== before, '위에서'); await click('다가가기'); await until(async () => (await load()).camera.keys.length > 1, '다가가기'); await sleep(800); await shot('3_카메라'); step(`카메라: '위에서', '다가가기'`);

  await run(`studio.say('하늘 위에서 아래로 쿵 하고 떨어지는 연출', {}, 'request')`); await until(async () => (await load()).action === '위에서 쿵 하고 떨어진다', '말로 부탁하기'); await until(async () => (await call('api/notes')).notes.at(-1).status === 'done', '답');
  const said = fs.readFileSync(path.join(tmp, 'said'), 'utf8'); assert.match(said, /쿵 하고 떨어지는/); assert.match(said, /PICTURE True/); await sleep(800); await shot('4_말로부탁'); step('말로 부탁하기: 글과 그림이 가고, 답이 장면에 들어옴');
  const old = S.scenes.s1.shots[0].action; await run(`dispatchEvent(new KeyboardEvent('keydown', { key: 'z', ctrlKey: true, bubbles: true })); document.activeElement?.blur(); document.body.dispatchEvent(new KeyboardEvent('keydown', { key: 'z', ctrlKey: true, bubbles: true }))`).catch(() => {}); await until(async () => (await load()).action === old, '되돌리기'); step('Ctrl+Z로 되돌리기');

  await run(`await studio.open('s4', 0)`); await run(`document.getElementById('export').click()`); await sleep(300); await click('영상 파일'); await run(`document.querySelectorAll('#panel .list')[0].querySelectorAll('.item')[1].click()`); await sleep(200);
  const made = async () => { await run(`studio.A.last = null; document.getElementById('make').click()`); await sleep(3000); console.log('  ' + await run(`return document.getElementById('busy').textContent`)); return until(() => run('return !studio.A.busy && studio.A.last?.path && [studio.A.last.path, studio.A.last.url]'), 'MP4 만들기', 1500); };
  const [file, link] = await made(); assert(!link.includes('\\'), link); assert.equal((await fetch(url + link.slice(1))).headers.get('content-type'), 'video/mp4'); const real = process.env.STUDIO_RUN ? file.replace(/^Z:/, '').replaceAll('\\', '/') : file; fs.copyFileSync(real, path.join(out, 'cut.mp4')); await sleep(1500); await shot('5_내보내기');
  const v = spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'stream=codec_type,width,height,nb_frames', '-of', 'json', real], { encoding: 'utf8' }); console.log('  ' + (v.stdout || String(v.error)).replace(/\s+/g, ' ')); step(`MP4 내보내기: ${path.win32.basename(real)} ${Math.round(fs.statSync(real).size / 1024)}KB`);
  const [again] = await made(); step(`같은 영상을 다시 내보내기: ${path.win32.basename(again)}`); assert.deepEqual(errors, []);
} catch (e) { console.error(e); code = 1; await Promise.race([state?.().then(s => console.error(s), e => console.error(String(e))), sleep(5000)]); }
finally {
  chrome?.kill(); if (win) spawnSync('taskkill', ['/F', '/T', '/PID', String(server.pid)]); else server.kill('SIGINT'); await sleep(800); try { fs.rmSync(tmp, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { /* 남아도 된다 */ }
}
process.exit(code);
