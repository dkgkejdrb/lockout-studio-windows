"""Windows에서만 도는 시험. 가짜 claude와 가짜 설치 파일을 쓰고 실제 계정은 쓰지 않는다."""
import http.server, json, os, shutil, socket, subprocess as sp, sys, tempfile, threading, time, unittest, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
from server import connect, docs, editors, export, windows

def port():
    with socket.socket() as s: s.bind(('127.0.0.1', 0)); return s.getsockname()[1]
def call(p, path, body=None):
    r = urllib.request.Request(f'http://127.0.0.1:{p}{path}', None if body is None else json.dumps(body).encode(), {'X-Studio': '1', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(r, timeout=20) as f: return json.load(f)
def until(f, seconds=20):
    end = time.time() + seconds; last = None
    while time.time() < end:
        try:
            last = f()
            if last: return last
        except OSError as e: last = e
        time.sleep(.1)
    raise AssertionError(f'끝나지 않음: {last}')

@unittest.skipUnless(windows.ON, 'Windows에서만')
class Windows(unittest.TestCase):
    def setUp(self): self.t = Path(tempfile.mkdtemp(prefix='한글 이름 ')); self.env = dict(os.environ)
    def tearDown(self): os.environ.clear(); os.environ.update(self.env); shutil.rmtree(self.t, ignore_errors=True)

    def test_busy_file(self):
        """읽는 중인 파일도 잠시 기다렸다 바꾼다."""
        p = self.t/'a.json'; docs.write(p, dict(n=1)); f = p.open('rb'); threading.Timer(.4, f.close).start(); docs.write(p, dict(n=2)); self.assertEqual(docs.read(p), dict(n=2)); self.assertEqual([x.name for x in self.t.iterdir()], ['a.json'])
    def test_export_while_playing(self):
        """앞서 내보낸 영상을 다른 프로그램이 열고 있으면 새 이름으로 둔다."""
        old = self.t/'edit.mp4'; old.write_bytes(b'old')
        id = export.start(self.t, dict(w=16, h=16, width=16, height=16, fps=24, file=['edit.mp4'])); export.frame(id, bytes(16 * 16 * 4))
        with old.open('rb'): out = export.finish(id)
        self.assertEqual((out.name, old.read_bytes()), ('edit-2.mp4', b'old')); self.assertGreater(out.stat().st_size, 100)
    def test_finds_claude(self):
        """데스크톱 앱(WindowsApps, AnthropicClaude)은 건너뛰고, npm으로 깐 것은 안쪽 exe를 고른다."""
        app, old, npm = self.t/'WindowsApps', self.t/'AnthropicClaude', self.t/'npm'; app.mkdir(); (app/'claude.exe').touch(); old.mkdir(); (old/'claude.exe').touch(); npm.mkdir(); (npm/'claude.cmd').touch(); os.environ['PATH'] = f'{app};{old};{npm}'
        self.assertEqual(windows.find('claude'), str(npm/'claude.cmd')); real = npm/'node_modules/@anthropic-ai/claude-code/bin/claude.exe'; real.parent.mkdir(parents=True); real.touch(); self.assertEqual(windows.find('claude'), str(real))
    def test_stop_ends_children(self):
        p = sp.Popen([sys.executable, '-c', 'import subprocess, sys; c = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"]); print(c.pid, flush=True); c.wait()'], stdout=sp.PIPE, text=True); child = p.stdout.readline().strip(); editors.stop(p); p.wait(5); p.stdout.close()
        self.assertNotIn(child, sp.run(['tasklist', '/FI', f'PID eq {child}', '/NH'], capture_output=True, text=True).stdout.split())

    def test_fetch(self):
        """curl이 거절되면 PowerShell로 받고, 둘 다 안 되면 이유를 말한다."""
        class Web(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                ok = 'PowerShell' in self.headers.get('User-Agent', '') and self.path == '/a.ps1'; self.send_response(200 if ok else 403); self.end_headers(); self.wfile.write(b'param()\n' if ok else b'')
            def log_message(self, *a): pass
        s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Web); threading.Thread(target=s.serve_forever, daemon=True).start(); at = f'http://127.0.0.1:{s.server_port}'
        try:
            self.assertEqual(windows.fetch(at + '/a.ps1', self.t/'a.ps1'), b'param()\n')
            os.environ['STUDIO_INSTALL_URL'] = at + '/b.ps1'; c = connect.Connect(); c.do('claude', 'install'); until(lambda: not c.state()[0]['doing'], 60); self.assertRegex(c.state()[0]['error'], '직접 설치.*이유: .*403.*403')
        finally: s.shutdown(); s.server_close()

    def test_install_and_login(self):
        """설치하기, 로그인, 로그아웃 단추."""
        home = self.t/'bin'; home.mkdir(); places, dirs, extra = editors.PLACES, windows.DIRS, editors.ALL['claude'].extra; editors.PLACES, windows.DIRS = [home], []; c = connect.Connect(); one = lambda: c.state()[0]; os.environ['PATH'] = os.environ['SystemRoot'] + '\\System32;' + os.environ['SystemRoot'] + '\\System32\\WindowsPowerShell\\v1.0'
        cli = self.t/'cli.py'; cli.write_text(f'''import os, sys, time
t = {str(self.t)!r}; f = lambda n: os.path.join(t, n); what = sys.argv[2]
if what == 'status': sys.exit(not os.path.exists(f('in')))
if what == 'logout': os.remove(f('in'))
if what == 'login':
    print('visit: https://claude.ai/oauth/authorize?x=1', flush=True)
    while not os.path.exists(f('go')): time.sleep(.05)
    open(f('in'), 'w').close()
''', encoding='utf-8')
        ps = self.t/'x.ps1'; ps.write_text(f'param([string]$Target = "latest")\nSet-Content -Encoding Default -LiteralPath "{home}\\claude.cmd" -Value \'@"{sys.executable}" "%~dp0..\\cli.py" %*\'\n', encoding='utf-8-sig'); os.environ['STUDIO_INSTALL_URL'] = ps.as_uri()
        try:
            self.assertFalse(one()['installed']); c.do('claude', 'install'); until(lambda: not one()['doing']); self.assertIsNone(one()['error']); self.assertTrue(one()['installed'])
            c.do('claude', 'login'); until(lambda: one()['url']); (self.t/'go').touch(); until(lambda: not one()['doing']); self.assertEqual((one()['signed'], one()['error']), (True, None)); c.do('claude', 'logout'); self.assertFalse(one()['signed'])
            (self.t/'go').unlink(); c.do('claude', 'login'); until(lambda: one()['url']); c.do('claude', 'stop'); until(lambda: not one()['doing']); self.assertIsNone(one()['error'])
            ps.write_text('<html>지역 제한</html>', encoding='utf-8'); c.do('claude', 'install'); until(lambda: not one()['doing']); self.assertIn('예상과', one()['error'])
        finally: editors.PLACES, windows.DIRS, editors.ALL['claude'].extra = places, dirs, extra

    def test_start_twice_and_restart(self):
        """한글과 빈칸이 든 폴더에서 studio.cmd로 켠다. 같은 포트에 겹쳐 켜지지 않고, 서버 코드를 고치면 같은 창에서 다시 켜진다."""
        s = self.t/'새 폴더 (1)'; skip = shutil.ignore_patterns('exports', '.history', '.bake', '__pycache__', '.studio', '.git', '_*'); shutil.copytree(ROOT, s, ignore=skip); n = port(); log = (self.t/'log').open('wb')
        cmd = [str(s/'studio.cmd'), '--no-open', '--no-page', '--port', str(n)]; p = sp.Popen(cmd, cwd=self.t, stdout=log, stderr=log)
        try:
            self.assertEqual(until(lambda: call(n, '/api/hello', {}))['studio'], str(s.resolve()))
            w = call(n, '/api/state'); self.assertTrue(w['mac']); self.assertTrue(w['home'].endswith('/films')); self.assertNotIn('\\', w['home'])
            two = sp.run(cmd, cwd=self.t, capture_output=True, timeout=30); self.assertEqual(two.returncode, 1); self.assertIn(str(n), two.stdout.decode('utf-8'))
            with urllib.request.urlopen(f'http://127.0.0.1:{n}/style.css') as r: self.assertEqual(r.headers['Content-Type'], 'text/css')
            f = s/'server/check.py'; time.sleep(2.5); f.write_text(f.read_text(encoding='utf-8') + '\nAGAIN = 1\n', encoding='utf-8'); until(lambda: (self.t/'log').read_text(encoding='utf-8').count(f'127.0.0.1:{n}/') == 2); self.assertTrue(until(lambda: call(n, '/api/hello', {}))); self.assertIsNone(p.poll())
        finally: windows.stop(p); p.wait(10); log.close()
        said = (self.t/'log').read_text(encoding='utf-8'); self.assertEqual(said.count(f'http://127.0.0.1:{n}/'), 2, said); self.assertNotIn('Traceback', said)

    def test_no_python(self):
        """Python이 없으면 설치하지 않고 알려 준다."""
        os.environ['PATH'] = os.environ['SystemRoot'] + '\\System32'; os.environ['LocalAppData'] = os.environ['ProgramFiles'] = str(self.t)
        r = sp.run([str(ROOT/'studio.cmd')], capture_output=True, timeout=30); self.assertEqual(r.returncode, 1); self.assertIn('Python이 없습니다', r.stderr.decode('utf-8')); self.assertEqual(r.stdout, b'')
        r = sp.run([str(ROOT/'Start-Windows.bat')], stdin=sp.DEVNULL, capture_output=True, timeout=30); self.assertIn('Python이 없습니다', r.stdout.decode('utf-8'))
    def test_inside_zip(self):
        shutil.copy(ROOT/'Start-Windows.bat', self.t); r = sp.run([str(self.t/'Start-Windows.bat')], stdin=sp.DEVNULL, capture_output=True, timeout=30); self.assertIn('압축을 먼저 풀어', r.stdout.decode('utf-8'))

if __name__ == '__main__': unittest.main()
