"""Windows에서만 쓰는 것. ON이 아니면(Mac, 리눅스) 여기의 어떤 것도 쓰이지 않는다.

    python -m server.windows          무엇이 준비됐는지 보여 준다. 아무것도 설치하지 않는다(setup.cmd)
    python -m server.windows start    켜기 전에 빠진 것을 알려 준다(Start-Windows.bat)
"""
import os, shutil, subprocess as sp, sys
from pathlib import Path

ON = os.name == 'nt'
HOME = Path.home()
LOCAL, ROAM = Path(os.environ.get('LOCALAPPDATA') or HOME/'AppData/Local'), Path(os.environ.get('APPDATA') or HOME/'AppData/Roaming')
# 방금 설치해서 PATH에 아직 없을 때 찾아볼 곳: 공식 설치 파일, winget, npm, scoop, Chocolatey, 손으로 푼 ffmpeg
DIRS = [HOME/'.local/bin', LOCAL/'Microsoft/WinGet/Links', Path('C:/Program Files/WinGet/Links'), LOCAL/'Programs/OpenAI/Codex/bin', ROAM/'npm', HOME/'scoop/shims', Path('C:/ProgramData/chocolatey/bin'), Path('C:/Program Files/ffmpeg/bin'), Path('C:/ffmpeg/bin')]
MADE = '2026-12-30 판 4'   # 켤 때 보여 준다. 옛 폴더를 켠 것인지 알아볼 수 있다
RESTART = 75   # studio.cmd는 이 값으로 끝나면 서버를 다시 켠다

def find(*names, extra=()):
    """exe를 먼저, 없으면 cmd. WindowsApps와 AnthropicClaude의 claude.exe는 Claude Code가 아니라 데스크톱 앱이라 건너뛴다."""
    path = [Path(d) for d in os.environ.get('PATH', '').split(os.pathsep) if d and not any(app in d.lower() for app in ('windowsapps', 'anthropicclaude'))]
    for n in names:
        for d in [*path, *extra, *DIRS]:
            for end in ('.exe', '.cmd'):
                p = d/(n + end)
                if not p.is_file(): continue
                real = d/'node_modules/@anthropic-ai/claude-code/bin/claude.exe'   # npm의 claude.cmd는 이 파일을 부른다. 따옴표가 든 값이 깨지지 않게 바로 부른다
                return str(real if n == 'claude' and end == '.cmd' and real.is_file() else p)
        for pack in (LOCAL/'Microsoft/WinGet/Packages', Path('C:/Program Files/WinGet/Packages')):   # 뒤의 것은 관리자가 모두에게 깐 것
            for how in (f'*/{n}.exe', f'*/*/bin/{n}.exe'):
                p = next(iter(sorted(pack.glob(how), reverse=True)), None)
                if p: return str(p)
    return None

def higgsfield():
    """글에 어떤 글자가 있어도 되도록 cmd를 거치지 않는 안쪽 실행 파일만 쓴다."""
    out = find('higgsfield', 'higgs'); p = Path(out).parent/'node_modules/@higgsfield/cli/vendor/hf.exe' if out else None
    return str(p) if p and p.is_file() else None

def language():
    import ctypes
    return 'ko' if ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3ff == 0x12 else 'en'

def stop(p):
    """딸린 프로그램까지 함께 끈다."""
    if p.poll() is None: sp.run(['taskkill', '/F', '/T', '/PID', str(p.pid)], stdin=sp.DEVNULL, stdout=sp.DEVNULL, stderr=sp.DEVNULL)

def installer(file):
    """받아 둔 공식 설치 파일(ps1)을 돌리는 명령. PowerShell 7에서 켰으면 그 모듈 경로 때문에 Windows의 PowerShell이 제 기능을 찾지 못하므로 clean()의 환경 변수로 부른다."""
    path = str(file).replace("'", "''")
    return ['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', f"[Console]::OutputEncoding = [Text.Encoding]::UTF8; $ErrorActionPreference = 'Stop'; & '{path}'; exit [int]$LASTEXITCODE"]

def clean():
    """PowerShell을 부를 때 넘길 환경 변수. PowerShell 7의 모듈 경로가 섞이면 Windows의 PowerShell이 제 기능을 찾지 못한다."""
    return {k: v for k, v in os.environ.items() if k.upper() != 'PSMODULEPATH'}

def fetch(url, file):
    """공식 설치 파일 받기. 공식 안내처럼 Windows에 들어 있는 curl로, 안 되면 PowerShell로 받는다(파이썬으로 부르면 403으로 거절된다)."""
    curl = [os.path.join(os.environ.get('SystemRoot', 'C:/Windows'), 'System32/curl.exe'), '-fsSL', '--max-time', '60', '-o', str(file), url]
    q = lambda s: "'" + str(s).replace("'", "''") + "'"
    shell = ['powershell.exe', '-NoProfile', '-Command', "[Console]::OutputEncoding = [Text.Encoding]::UTF8; $ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'; "
             f"[Net.ServicePointManager]::SecurityProtocol = 'Tls12'; try {{ Invoke-WebRequest -UseBasicParsing -TimeoutSec 60 {q(url)} -OutFile {q(file)} }} catch {{ $_.Exception.Message; exit 1 }}"]
    why = []
    for cmd in (curl, shell):
        try: r = sp.run(cmd, stdin=sp.DEVNULL, stdout=sp.PIPE, stderr=sp.STDOUT, timeout=90, env=clean())
        except (OSError, sp.TimeoutExpired) as e: why.append(type(e).__name__); continue
        if not r.returncode and file.is_file() and file.stat().st_size: return file.read_bytes()
        why.append(' '.join(r.stdout.decode('utf-8', 'replace').split())[:160] or f'{r.returncode}')
    raise OSError(' / '.join(why))

def winget(pack):
    """공식 설치 파일이 도중에 멈출 때 쓰는 다른 길. 약관 동의가 필요하면 대신 동의하지 않고 멈춘다."""
    exe = shutil.which('winget')
    return exe and [exe, 'install', '-e', '--id', pack, '--source', 'winget', '--disable-interactivity']

HIDDEN = dict(creationflags=sp.CREATE_NO_WINDOW | sp.CREATE_NEW_PROCESS_GROUP) if ON else {}

def restart(root, args):
    """고친 서버 코드로 다시 켠다. 켜 둔 창이 있으면 그 창(studio.cmd)이 다시 켜고, 없으면 새로 띄우고 나간다."""
    sys.stdout.flush()
    if os.environ.get('STUDIO_LOOP'): os._exit(RESTART)
    sp.Popen([sys.executable, '-m', 'server.app', *args], cwd=root, stdin=sp.DEVNULL, stdout=sp.DEVNULL, stderr=sp.DEVNULL, **HIDDEN); os._exit(0)

# ── 준비된 것 보기
def report(login=True):
    from . import editors
    from .app import told
    from .voice import tool
    ok = lambda t: print('  [O] ' + t); no = lambda t, how: print(f'  [X] {t}\n        → {how}')
    ok(f"Python {sys.version.split()[0]}")
    if tool('ffmpeg') and tool('ffprobe'): ok(told('FFmpeg (영상 내보내기)', 'FFmpeg (video export)'))
    else: no(told('FFmpeg가 없습니다. 편집은 되지만 MP4를 만들 수 없습니다', 'FFmpeg is missing. You can edit, but not export MP4'), 'winget install Gyan.FFmpeg')
    found = editors.installed()
    if not found: no(told('Claude Code가 없습니다. 손으로 고칠 수는 있지만 말로 부탁할 수 없습니다', 'Claude Code is missing. You can edit by hand, but not by asking'), told('PowerShell에서: ', 'In PowerShell: ') + 'irm https://claude.ai/install.ps1 | iex')
    for id, cmd in found.items():
        e = editors.ALL[id]
        if not login: ok(e.label)
        elif e.ready(cmd): ok(e.label + told(' 로그인됨', ': signed in'))
        else: no(e.label + told('에 로그인이 필요합니다', ' is installed but not signed in'), e.login)

def running(port):
    """이 폴더의 스튜디오가 이미 켜져 있는지."""
    os.environ['STUDIO_PORT'] = str(port)
    from . import mcp
    return bool(mcp.alive())

def main():
    from .app import PORT, told
    import webbrowser
    if sys.argv[1:2] == ['start']:
        print(told(f'블록아웃 스튜디오를 켭니다 (Windows {MADE})\n', f'Starting Blockout Studio (Windows {MADE.replace("판", "build")})\n')); report(login=False)
        if running(PORT): webbrowser.open(f'http://127.0.0.1:{PORT}/'); print(told('\n이미 켜져 있어서 화면만 다시 열었습니다. 이 창은 닫아도 됩니다.', '\nIt is already running, so only the page was opened. You can close this window.')); sys.exit(10)
        print(told('\n쓰는 동안 이 창을 닫지 마세요. 창을 닫으면 스튜디오도 꺼집니다.\n', '\nKeep this window open while you work. Closing it stops the studio.\n')); return
    print(told('블록아웃 스튜디오 준비 점검 (아무것도 설치하지 않습니다)\n', 'Blockout Studio check (installs nothing)\n')); report()
    if '--test' in sys.argv: sys.exit(sp.run([sys.executable, '-m', 'unittest', 'discover', 'tests'], cwd=Path(__file__).resolve().parent.parent).returncode)

if __name__ == '__main__': main()
